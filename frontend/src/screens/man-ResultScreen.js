import { Image, ScrollView, StyleSheet, Text, View } from 'react-native';
import { Card, SectionTitle } from '../components/Card';
import { EvidenceCard } from '../components/EvidenceCard';
import { Header } from '../components/Header';
import { GroqScoreCard } from '../components/GroqScoreCard';
import { MLScoreCard } from '../components/man-MLScoreCard';

export const ResultScreen = ({ route, navigation, theme }) => {
  const params = route?.params || {};
  const proof = params.proof || {};
  const verification = params.verification || {};
  const mlAnalysis = params.mlAnalysis || proof.mlAnalysis || null;
  const groqAnalysis = params.groqAnalysis || params.groq || proof.groq || null;
  const photoData = params.photoData || null;
  const fileName = params.fileName || photoData?.name || 'photo_capture.jpg';
  const physicalFingerprint = mlAnalysis?.metadataFingerprint || proof?.exif || params.metadata?.exif || {};

  const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: theme.colors.background },
    content: { paddingHorizontal: theme.spacing.lg, paddingBottom: theme.spacing.xxxl },
    status: { alignItems: 'center', paddingVertical: theme.spacing.xl },
    statusTitle: { ...theme.typography.title, color: theme.colors.text, marginBottom: 4 },
    statusSubtitle: { ...theme.typography.callout, color: theme.colors.textSecondary, textAlign: 'center' },
    photo: { width: '100%', aspectRatio: 16 / 9, backgroundColor: theme.colors.surface },
  });

  const groqClassification = groqAnalysis?.imageAnalysis?.groqClassification || groqAnalysis?.groqClassification || 'UNKNOWN';
  const groqConfidence = groqAnalysis?.imageAnalysis?.confidence ?? groqAnalysis?.confidence ?? 0;

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      <Header title="Result" theme={theme} onBack={() => navigation.navigate('Home')} />
      <View style={styles.content}>
        <View style={styles.status}>
          <Text style={styles.statusTitle}>A.U.R.A. Result</Text>
          <Text style={styles.statusSubtitle}>Groq classification: {groqClassification} ({groqConfidence}% confidence)</Text>
        </View>

        {photoData?.uri && (
          <Card theme={theme} style={{ padding: 0, overflow: 'hidden', marginBottom: theme.spacing.md }}>
            <Image source={{ uri: photoData.uri }} style={styles.photo} resizeMode="cover" />
            <Text style={{ ...theme.typography.footnote, color: theme.colors.text, padding: theme.spacing.md }}>{fileName}</Text>
          </Card>
        )}

        {groqAnalysis && (
          <View style={{ marginTop: theme.spacing.md }}>
            <SectionTitle title="AI DETECTION ANALYSIS" theme={theme} />
            <MLScoreCard
              groq={groqAnalysis}
              isRecaptured={groqAnalysis?.screenReplay?.isScreenReplay === true}
              screenConfidence={groqAnalysis?.screenReplay?.confidence}
              theme={theme}
            />
          </View>
        )}

        {groqAnalysis && (
          <View style={{ marginTop: theme.spacing.md }}>
            <SectionTitle title="GROQ VLM ANALYSIS" theme={theme} />
            <GroqScoreCard groq={groqAnalysis} theme={theme} />
          </View>
        )}

        <View style={{ marginTop: theme.spacing.md }}>
          <SectionTitle title="PHYSICAL EVIDENCE" theme={theme} />
          <EvidenceCard fingerprint={physicalFingerprint} theme={theme} />
        </View>

        <View style={{ marginTop: theme.spacing.md }}>
          <SectionTitle title="PROOF ID" theme={theme} />
          <Card theme={theme}>
            <Text style={{ ...theme.typography.caption, color: theme.colors.textMuted }}>CRYPTOGRAPHIC PROOF IDENTIFIER</Text>
            <Text style={{ ...theme.typography.callout, color: theme.colors.primary || theme.colors.accent, fontWeight: '700', marginTop: 6 }}>
              {proof.id || verification.proofId || 'AURA-VERIFIED'}
            </Text>
          </Card>
        </View>
      </View>
    </ScrollView>
  );
};
