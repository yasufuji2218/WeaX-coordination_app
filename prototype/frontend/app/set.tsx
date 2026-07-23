import { useRouter } from 'expo-router';
import { Alert, StyleSheet, Text, TouchableOpacity, View } from 'react-native';

import { BackButton } from '@/components/BackButton';
import { colors } from '@/constants/theme';

export default function SettingsScreen() {
  const router = useRouter();
  return (
    <View style={styles.container}>
      <BackButton label="ホーム" />
      <Text style={styles.title}>設定</Text>
      <TouchableOpacity
        style={styles.item}
        onPress={() =>
          Alert.alert(
            'デモの利用について',
            '分析結果は参考情報です。公開リポジトリに個人情報や秘密鍵を保存しないでください。',
          )
        }
      >
        <Text style={styles.itemTitle}>デモの利用について</Text>
        <Text style={styles.itemText}>注意事項とデータの扱い</Text>
      </TouchableOpacity>
      <TouchableOpacity
        style={styles.item}
        onPress={() => Alert.alert('バージョン情報', 'WeaX 1.0.0')}
      >
        <Text style={styles.itemTitle}>バージョン情報</Text>
        <Text style={styles.itemText}>WeaX 1.0.0</Text>
      </TouchableOpacity>
      <TouchableOpacity
        style={[styles.item, styles.endDemo]}
        onPress={() => router.replace('/')}
      >
        <Text style={styles.endTitle}>デモを終了</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, paddingTop: 56, paddingHorizontal: 20, backgroundColor: colors.background },
  title: { color: colors.navy, fontSize: 28, fontWeight: '800', marginTop: 32, marginBottom: 22 },
  item: { padding: 19, borderRadius: 17, marginBottom: 13, backgroundColor: colors.surface },
  itemTitle: { color: colors.text, fontSize: 17, fontWeight: '800' },
  itemText: { color: colors.muted, marginTop: 4 },
  endDemo: { backgroundColor: colors.pink },
  endTitle: { color: colors.surface, fontSize: 17, fontWeight: '800' },
});
