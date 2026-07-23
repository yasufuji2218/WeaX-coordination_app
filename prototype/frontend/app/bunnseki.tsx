import { useLocalSearchParams, useRouter } from 'expo-router';
import { useMemo } from 'react';
import {
  Image,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

import { BackButton } from '@/components/BackButton';
import { ChatPanel } from '@/components/ChatPanel';
import { colors } from '@/constants/theme';
import { AnalysisResult, imageUrl } from '@/src/services/api';

export default function AnalysisScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{ result?: string }>();
  const result = useMemo<AnalysisResult | null>(() => {
    try {
      return params.result ? JSON.parse(params.result) : null;
    } catch {
      return null;
    }
  }, [params.result]);

  if (!result) {
    return (
      <View style={styles.error}>
        <Text style={styles.errorText}>分析結果を読み込めませんでした。</Text>
        <TouchableOpacity onPress={() => router.replace('/home')}>
          <Text style={styles.homeLink}>ホームへ戻る</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const rows = [
    ['カテゴリ', result.label],
    ['カラー', result.color],
    ['おすすめ気温', `${result.temp_min}〜${result.temp_max}℃`],
    ['天気', result.weather],
    ['シーン', result.scene],
    ['信頼度', `${result.confidence}%`],
  ];

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <BackButton />
      <Text style={styles.eyebrow}>AI ANALYSIS</Text>
      <Text style={styles.title}>この服の分析結果</Text>
      <Image source={{ uri: imageUrl(result.image_url) }} style={styles.image} />
      <View style={styles.resultCard}>
        {rows.map(([label, value]) => (
          <View key={label} style={styles.row}>
            <Text style={styles.label}>{label}</Text>
            <Text style={styles.value}>{value}</Text>
          </View>
        ))}
      </View>
      <View style={styles.registered}>
        <Text style={styles.registeredTitle}>✓ クローゼットに登録済み</Text>
        <Text style={styles.registeredText}>
          分析の完了時に、安全なファイル名と分析データで登録されています。
        </Text>
      </View>
      <ChatPanel contextType="analysis" context={result} />
      <TouchableOpacity style={styles.homeButton} onPress={() => router.replace('/home')}>
        <Text style={styles.homeButtonText}>ホームへ戻る</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, paddingTop: 56, paddingHorizontal: 20, paddingBottom: 44, backgroundColor: colors.background },
  eyebrow: { color: colors.pink, fontWeight: '800', letterSpacing: 2, marginTop: 28 },
  title: { color: colors.navy, fontSize: 28, fontWeight: '800', marginTop: 4, marginBottom: 18 },
  image: { width: '100%', aspectRatio: 1.3, borderRadius: 24, backgroundColor: colors.border },
  resultCard: { marginTop: 16, padding: 18, borderRadius: 20, backgroundColor: colors.surface },
  row: { flexDirection: 'row', justifyContent: 'space-between', gap: 16, paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: colors.background },
  label: { color: colors.muted },
  value: { flex: 1, color: colors.text, fontWeight: '700', textAlign: 'right' },
  registered: { marginTop: 14, padding: 16, borderRadius: 16, backgroundColor: colors.pinkSoft },
  registeredTitle: { color: colors.navy, fontWeight: '800' },
  registeredText: { color: colors.muted, lineHeight: 20, marginTop: 4 },
  homeButton: { alignItems: 'center', marginTop: 18, padding: 14 },
  homeButtonText: { color: colors.navy, fontWeight: '700' },
  error: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: 24, backgroundColor: colors.background },
  errorText: { color: colors.text, fontSize: 18 },
  homeLink: { color: colors.pink, fontWeight: '700', marginTop: 18 },
});
