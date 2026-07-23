import { useRouter } from 'expo-router';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';

import { colors } from '@/constants/theme';

export default function DemoStartScreen() {
  const router = useRouter();
  return (
    <View style={styles.container}>
      <View style={styles.sun} />
      <Text style={styles.tagline}>天気で迷わない、服選びが変わる</Text>
      <Text style={styles.title}>WeaX</Text>
      <Text style={styles.subtitle}>Weather × Closet × DX</Text>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>ポートフォリオ用デモ</Text>
        <Text style={styles.description}>
          認証機能は接続していません。デモを始めると、天気・衣類分析・
          コーディネート提案の画面を確認できます。
        </Text>
        <TouchableOpacity
          style={styles.button}
          onPress={() => router.replace('/home')}
        >
          <Text style={styles.buttonText}>デモをはじめる</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
    backgroundColor: colors.navy,
    overflow: 'hidden',
  },
  sun: {
    position: 'absolute',
    top: -90,
    right: -70,
    width: 250,
    height: 250,
    borderRadius: 125,
    backgroundColor: colors.pink,
    opacity: 0.75,
  },
  tagline: { color: colors.pinkSoft, fontSize: 17, marginBottom: 8 },
  title: {
    color: colors.surface,
    fontSize: 58,
    fontWeight: '800',
    letterSpacing: 2,
  },
  subtitle: {
    color: colors.pinkSoft,
    fontSize: 16,
    letterSpacing: 2,
    marginBottom: 36,
  },
  card: {
    width: '100%',
    maxWidth: 520,
    padding: 24,
    borderRadius: 24,
    backgroundColor: colors.surface,
  },
  cardTitle: {
    color: colors.navy,
    fontWeight: '800',
    fontSize: 19,
    marginBottom: 8,
  },
  description: { color: colors.muted, lineHeight: 24, marginBottom: 22 },
  button: {
    alignItems: 'center',
    padding: 15,
    borderRadius: 14,
    backgroundColor: colors.pink,
  },
  buttonText: { color: colors.surface, fontSize: 17, fontWeight: '800' },
});
