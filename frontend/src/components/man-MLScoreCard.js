/**
 * man-MLScoreCard
 *
 * Test-branch variant of MLScoreCard.
 * It keeps the existing ML card presentation but renders the Groq VLM
 * classification/confidence/risk as the displayed analysis input.
 * The original MLScoreCard.js is intentionally untouched.
 */

import { Text, View } from 'react-native';
import { Card } from './Card';

const CLASS_CONFIG = {
  AI_GENERATED: { label: 'AI GENERATED', emoji: '🤖', color: '#EF4444', bg: '#EF444420', border: '#EF4444' },
  REAL_CAMERA: { label: 'REAL CAMERA', emoji: '📷', color: '#22C55E', bg: '#22C55E20', border: '#22C55E' },
  AUTHENTIC_CAMERA: { label: 'REAL CAMERA', emoji: '📷', color: '#22C55E', bg: '#22C55E20', border: '#22C55E' },
  REAL_WORLD: { label: 'REAL CAMERA', emoji: '📷', color: '#22C55E', bg: '#22C55E20', border: '#22C55E' },
  SCREEN_REPLAY: { label: 'SCREEN CAPTURED', emoji: '📺', color: '#EF4444', bg: '#EF444415', border: '#EF4444' },
  SCREEN_RECAPTURE: { label: 'SCREEN CAPTURED', emoji: '📺', color: '#EF4444', bg: '#EF444415', border: '#EF4444' },
  UNKNOWN: { label: 'NOT VERIFIED', emoji: '⚠️', color: '#F59E0B', bg: '#F59E0B20', border: '#F59E0B' },
};

export const MLScoreCard = ({ groq, isRecaptured = false, screenConfidence = null, isLoading, theme }) => {
  const { colors, spacing, typography } = theme;

  if (isLoading) {
    return (
      <Card theme={theme}>
        <Text style={{ ...typography.callout, color: colors.textSecondary, fontWeight: '600' }}>
          Running ML Analysis...
        </Text>
      </Card>
    );
  }

  if (!groq) {
    return (
      <Card theme={theme}>
        <Text style={{ ...typography.callout, color: colors.textMuted, textAlign: 'center' }}>
          ⚠️ ML analysis unavailable
        </Text>
      </Card>
    );
  }

  const imageAnalysis = groq.imageAnalysis || groq;
  const screenReplay = groq.screenReplay || {};
  const rawClassification = imageAnalysis.groqClassification || imageAnalysis.classification || 'UNKNOWN';
  const classification = isRecaptured || screenReplay.isScreenReplay === true
    ? 'SCREEN_REPLAY'
    : rawClassification;
  const cfg = CLASS_CONFIG[classification] || CLASS_CONFIG.UNKNOWN;
  const confidence = screenReplay.isScreenReplay === true
    ? (screenConfidence ?? screenReplay.confidence ?? 95)
    : (imageAnalysis.confidence ?? 0);
  const aiRisk = screenReplay.isScreenReplay === true
    ? 0
    : (imageAnalysis.aiProbability ?? 0);
  const reasoning = imageAnalysis.reasoning || screenReplay.reasoning || 'No Groq reasoning returned.';

  return (
    <Card theme={theme}>
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: spacing.sm }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: cfg.bg, borderWidth: 1, borderColor: cfg.border, borderRadius: 20, paddingHorizontal: spacing.md, paddingVertical: 5, gap: 6 }}>
          <Text style={{ fontSize: 13 }}>{cfg.emoji}</Text>
          <Text style={{ ...typography.footnote, fontWeight: '700', color: cfg.color, letterSpacing: 0.5 }}>{cfg.label}</Text>
        </View>
        <Text style={{ ...typography.caption, color: colors.textMuted, fontWeight: '600' }}>{Number(confidence).toFixed(1)}% Confidence</Text>
      </View>

      <Text style={{ ...typography.callout, color: colors.textSecondary, marginBottom: spacing.md, lineHeight: 20 }}>
        Groq VLM classification displayed through the ML analysis card.
      </Text>

      <View style={{ backgroundColor: colors.surface, borderRadius: 12, padding: spacing.md, borderWidth: 1, borderColor: colors.border }}>
        <Text style={{ ...typography.caption, color: colors.textMuted, fontWeight: '700', letterSpacing: 0.8, marginBottom: spacing.xs }}>
          FORENSIC MODEL EVALUATION
        </Text>

        <View style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: spacing.sm }}>
          <Text style={{ ...typography.callout, color: colors.text, fontWeight: '600' }}>Groq VLM Result</Text>
          <Text style={{ ...typography.callout, color: cfg.color, fontWeight: '700' }}>{cfg.label}</Text>
        </View>
        <View style={{ height: 1, backgroundColor: colors.divider }} />

        <View style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: spacing.sm }}>
          <Text style={{ ...typography.callout, color: colors.text, fontWeight: '600' }}>AI Generation Risk</Text>
          <Text style={{ ...typography.callout, color: aiRisk >= 50 ? colors.error : colors.authentic, fontWeight: '700' }}>{aiRisk}% AI Risk</Text>
        </View>
        <View style={{ height: 1, backgroundColor: colors.divider }} />

        <View style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: spacing.sm }}>
          <Text style={{ ...typography.callout, color: colors.text, fontWeight: '600' }}>Screen Replay</Text>
          <Text style={{ ...typography.callout, color: screenReplay.isScreenReplay ? colors.error : colors.authentic, fontWeight: '700' }}>
            {screenReplay.isScreenReplay ? `${screenReplay.confidence ?? 95}% Screen Risk` : '0% Screen Risk'}
          </Text>
        </View>

        <View style={{ height: 1, backgroundColor: colors.divider, marginVertical: spacing.xs }} />
        <Text style={{ ...typography.caption, color: colors.textMuted, fontWeight: '600', marginBottom: 4 }}>REASONING:</Text>
        <Text style={{ ...typography.footnote, color: colors.text, lineHeight: 18 }}>{reasoning}</Text>
      </View>
    </Card>
  );
};
