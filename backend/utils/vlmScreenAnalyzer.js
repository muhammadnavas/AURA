'use strict';

/**
 * AURA VLM Screen-Replay Classifier
 * ====================================
 * Uses the Groq API (llama-4-scout-17b) to classify whether a captured image
 * is a SECOND COPY (photo of a screen) or a GENUINE physical document/scene.
 *
 * Key design decisions:
 *  - temperature=0.2 for deterministic classification
 *  - Structured JSON output forced via system prompt
 *  - Hard fallback: if API key is missing or call fails, returns isScreenReplay=false
 *    so the rest of the pipeline isn't blocked
 *  - Timeout: 12 seconds (Groq is fast, but we need to bound latency for real-time use)
 */

const Groq = require('groq-sdk');

const GROQ_TIMEOUT_MS = 12000;

const SYSTEM_PROMPT = `You are a forensic image classifier specializing in detecting screen-replay fraud — where someone photographs a digital screen (phone, monitor, laptop, TV) to produce a second-copy image instead of capturing the real physical subject.

Your ONLY task is to determine: **Is this image a photograph taken OF a digital screen, or is it a genuine first-hand capture of a real physical scene/document?**

Look for these screen indicators:
- Visible screen bezel or device frame around the content
- Moiré interference patterns (subtle wavy grid overlaid on image)
- Screen glare, reflections, or specular highlights on a flat surface
- Pixel-grid shimmer or subpixel color fringing
- Unnatural color cast consistent with LCD/OLED emission (bluish-white, oversaturated)
- Digital UI elements (cursor, taskbar, browser chrome, scrollbars, status bars)
- Extremely flat, uniform lighting with no natural shadows or paper texture

Look for these genuine physical capture indicators:
- Paper texture, ink bleed, or fiber grain visible under magnification
- Natural, uneven ambient lighting with shadows
- Optical lens effects (genuine depth of field, natural chromatic aberration, real bokeh)
- Real-world context (hands, table, environment visible)

You must respond with ONLY valid JSON (no markdown, no explanation):
{
  "isScreenReplay": true | false,
  "confidence": 0.0-1.0,
  "reason": "one-sentence explanation"
}`;

const USER_PROMPT = `Analyze this image. Is it a photograph taken OF a digital screen (second copy / screen replay), or is it a genuine first-hand capture of a real physical scene or document?

Focus only on visual evidence of screen emission: glare, pixel grid, bezel, moire, flat uniform light, UI elements, etc.

Respond only with JSON: { "isScreenReplay": true/false, "confidence": 0.0-1.0, "reason": "..." }`;

/**
 * Classify whether an image is a screen-replay (second copy).
 *
 * @param {string} base64Image - Base64-encoded image (with or without data URI prefix)
 * @param {string} [mimeType='image/jpeg'] - MIME type of the image
 * @returns {Promise<{ isScreenReplay: boolean, confidence: number, reason: string, source: string }>}
 */
const classifyScreenReplay = async (base64Image, mimeType = 'image/jpeg') => {
  const apiKey = process.env.GROQ_API_KEY;

  if (!apiKey) {
    console.warn('[VLM] GROQ_API_KEY not set — skipping VLM screen-replay check.');
    return {
      isScreenReplay: false,
      confidence: 0,
      reason: 'VLM check skipped: GROQ_API_KEY not configured',
      source: 'vlm_skipped',
    };
  }

  // Strip data URI prefix if present
  const cleanBase64 = base64Image.replace(/^data:image\/\w+;base64,/, '');

  if (!cleanBase64 || cleanBase64.length < 100) {
    return {
      isScreenReplay: false,
      confidence: 0,
      reason: 'VLM check skipped: image too small or empty',
      source: 'vlm_skipped',
    };
  }

  const imageUrl = `data:${mimeType};base64,${cleanBase64}`;
  const client = new Groq({ apiKey });

  const timeoutPromise = new Promise((_, reject) =>
    setTimeout(() => reject(new Error('Groq VLM timeout after ' + GROQ_TIMEOUT_MS + 'ms')), GROQ_TIMEOUT_MS)
  );

  try {
    const groqCall = client.chat.completions.create({
      model: 'meta-llama/llama-4-scout-17b-16e-instruct',
      messages: [
        { role: 'system', content: SYSTEM_PROMPT },
        {
          role: 'user',
          content: [
            { type: 'text', text: USER_PROMPT },
            { type: 'image_url', image_url: { url: imageUrl } },
          ],
        },
      ],
      temperature: 0.2,
      max_completion_tokens: 256,
    });

    const response = await Promise.race([groqCall, timeoutPromise]);
    const rawContent = response.choices?.[0]?.message?.content?.trim() || '';

    // Strip markdown code fences if model wraps JSON in ```json ... ```
    const jsonText = rawContent.replace(/^```(?:json)?\n?/, '').replace(/\n?```$/, '').trim();

    let parsed;
    try {
      parsed = JSON.parse(jsonText);
    } catch (parseErr) {
      console.warn('[VLM] Could not parse JSON response:', rawContent);
      return {
        isScreenReplay: false,
        confidence: 0,
        reason: 'VLM response parse error: ' + rawContent.slice(0, 80),
        source: 'vlm_parse_error',
      };
    }

    const isScreen = Boolean(parsed.isScreenReplay);
    const confidence = typeof parsed.confidence === 'number'
      ? Math.min(1, Math.max(0, parsed.confidence))
      : (isScreen ? 0.8 : 0.2);
    const reason = typeof parsed.reason === 'string'
      ? parsed.reason
      : (isScreen ? 'VLM detected screen-replay indicators' : 'VLM: genuine physical capture');

    console.log('[VLM] Screen-replay classification:', { isScreen, confidence: confidence.toFixed(2), reason });

    return {
      isScreenReplay: isScreen,
      confidence,
      reason: isScreen
        ? 'SECOND-COPY DETECTED (VLM): ' + reason
        : reason,
      source: 'vlm_groq',
    };
  } catch (err) {
    console.warn('[VLM] Groq API error (non-blocking):', err.message);
    return {
      isScreenReplay: false,
      confidence: 0,
      reason: 'VLM check failed: ' + err.message,
      source: 'vlm_error',
    };
  }
};

module.exports = { classifyScreenReplay };
