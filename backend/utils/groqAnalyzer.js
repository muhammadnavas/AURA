/**
 * AURA Groq VLM Analyzer
 *
 * Uses Groq's vision-capable LLM (llama-4-scout) to classify an image
 * as AI-generated or real-camera captured.
 *
 * Returns a normalized aiProbability (0–100) and a short reasoning string.
 * Used as Model D in the metadataAnalyzer.js ensemble.
 */

'use strict';

const Groq = require('groq-sdk');

let groqClient = null;

/**
 * Lazily initialize the Groq client using the GROQ_API_KEY env variable.
 * Returns null if the key is not configured.
 */
const getGroqClient = () => {
  if (groqClient) return groqClient;
  const apiKey = process.env.GROQ_API_KEY;
  if (!apiKey) return null;
  groqClient = new Groq({ apiKey });
  return groqClient;
};

// Groq vision model
const GROQ_MODEL = 'meta-llama/llama-4-scout-17b-16e-instruct';

// Hard limit: base64 images larger than ~4MB may be rejected by the API
const MAX_BASE64_BYTES = 4 * 1024 * 1024;

/**
 * Analyze an image buffer via Groq's vision LLM and predict AI probability.
 *
 * @param {Buffer} imageBuffer - Raw image bytes
 * @returns {Promise<{
 *   aiProbability: number,   // 0–100
 *   reasoning: string,
 *   groqClassification: string,
 *   success: boolean,
 *   error?: string
 * }>}
 */
const analyzeWithGroq = async (imageBuffer) => {
  const client = getGroqClient();

  if (!client) {
    return {
      success: false,
      aiProbability: 50,
      groqClassification: 'UNKNOWN',
      reasoning: 'Groq API key not configured',
      error: 'GROQ_API_KEY not set',
    };
  }

  try {
    const base64Data = imageBuffer.toString('base64');

    if (base64Data.length > MAX_BASE64_BYTES) {
      return {
        success: false,
        aiProbability: 50,
        groqClassification: 'UNKNOWN',
        reasoning: 'Image too large for Groq VLM analysis (>4MB)',
        error: 'IMAGE_TOO_LARGE',
      };
    }

    const imageUrl = `data:image/jpeg;base64,${base64Data}`;

    const prompt = `You are an expert forensic image analyst specializing in detecting AI-generated images versus authentic real-world camera captures.

Analyze this image carefully and determine whether it is:
1. AI_GENERATED — Created by an AI model (Stable Diffusion, DALL-E, Midjourney, Firefly, Sora, GAN, etc.)
2. REAL_CAMERA — A genuine photograph taken by a physical camera (smartphone, DSLR, mirrorless, etc.)

Look for these forensic signals:
- Texture and noise patterns (AI images often have smooth, uniform noise vs. sensor grain in real cameras)
- Chromatic aberration (real lenses produce R/B channel fringing at edges; AI rarely does)
- JPEG compression artifacts and block structure
- Unnaturally perfect lighting or impossible physics
- Facial or human anatomical errors common in AI synthesis
- Background consistency and depth-of-field rendering

Respond ONLY in this exact JSON format (no markdown, no extra text):
{
  "classification": "AI_GENERATED" or "REAL_CAMERA",
  "ai_probability": <integer from 0 to 100>,
  "confidence": <integer from 0 to 100>,
  "reasoning": "<one concise sentence explaining the key forensic signal>"
}`;

    const response = await client.chat.completions.create({
      model: GROQ_MODEL,
      messages: [
        {
          role: 'user',
          content: [
            {
              type: 'image_url',
              image_url: { url: imageUrl },
            },
            {
              type: 'text',
              text: prompt,
            },
          ],
        },
      ],
      temperature: 0.1,
      max_tokens: 256,
    });

    const rawText = response.choices?.[0]?.message?.content?.trim() || '';

    // Strip any accidental markdown code fences
    const jsonText = rawText.replace(/^```json\s*/i, '').replace(/```\s*$/i, '').trim();
    let parsed;
    try {
      parsed = JSON.parse(jsonText);
    } catch {
      // Fallback: regex extraction
      const probMatch  = rawText.match(/"ai_probability"\s*:\s*(\d+)/);
      const classMatch = rawText.match(/"classification"\s*:\s*"(AI_GENERATED|REAL_CAMERA)"/i);
      const reasonMatch = rawText.match(/"reasoning"\s*:\s*"([^"]+)"/);
      if (probMatch) {
        parsed = {
          ai_probability: parseInt(probMatch[1], 10),
          classification: classMatch?.[1]?.toUpperCase() || 'UNKNOWN',
          confidence: 60,
          reasoning: reasonMatch?.[1] || 'Extracted from partial response',
        };
      } else {
        throw new Error(`Could not parse Groq response: ${rawText.slice(0, 200)}`);
      }
    }

    const aiProbability     = Math.max(0, Math.min(100, Number(parsed.ai_probability) || 50));
    const groqClassification = String(parsed.classification || 'UNKNOWN').toUpperCase();
    const reasoning          = String(parsed.reasoning || '').slice(0, 300);

    return {
      success: true,
      aiProbability,
      groqClassification,
      confidence: Math.max(0, Math.min(100, Number(parsed.confidence) || 70)),
      reasoning,
    };
  } catch (err) {
    return {
      success: false,
      aiProbability: 50,
      groqClassification: 'UNKNOWN',
      reasoning: `Groq analysis failed: ${err.message}`,
      error: err.message,
    };
  }
};

module.exports = { analyzeWithGroq };
