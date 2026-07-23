import { MaterialIcons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';

import { BackButton } from '@/components/BackButton';
import { colors } from '@/constants/theme';

export default function CameraScreen() {
  const router = useRouter();
  return (
    <View style={styles.container}>
      <BackButton label="ホーム" />
      <Text style={styles.eyebrow}>ADD TO CLOSET</Text>
      <Text style={styles.title}>服の追加方法を選択</Text>
      <Text style={styles.description}>
        写真はバックエンドで検証され、ランダムなファイル名で保存されます。
      </Text>
      <View style={styles.cards}>
        <TouchableOpacity
          style={styles.card}
          onPress={() => router.push('/TakePhotoScreen')}
        >
          <MaterialIcons name="add-a-photo" size={66} color={colors.pink} />
          <Text style={styles.cardTitle}>カメラで撮影</Text>
          <Text style={styles.cardText}>その場で服を撮影して分析</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.card}
          onPress={() => router.push('/choose')}
        >
          <MaterialIcons name="photo-library" size={66} color={colors.navy} />
          <Text style={styles.cardTitle}>クローゼットから選ぶ</Text>
          <Text style={styles.cardText}>登録済みの分析結果を開く</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    paddingTop: 56,
    paddingHorizontal: 20,
    backgroundColor: colors.background,
  },
  eyebrow: { color: colors.pink, fontWeight: '800', letterSpacing: 2, marginTop: 36 },
  title: { color: colors.navy, fontSize: 28, fontWeight: '800', marginTop: 5 },
  description: { color: colors.muted, lineHeight: 22, marginTop: 10, marginBottom: 26 },
  cards: { gap: 16 },
  card: {
    minHeight: 190,
    padding: 24,
    justifyContent: 'center',
    borderRadius: 24,
    backgroundColor: colors.surface,
  },
  cardTitle: { color: colors.text, fontSize: 20, fontWeight: '800', marginTop: 14 },
  cardText: { color: colors.muted, marginTop: 4 },
});
