import { ScrollView, StyleSheet, Text, View } from 'react-native';

import { BackButton } from '@/components/BackButton';
import { colors } from '@/constants/theme';

const demoUser = [
  ['表示名', 'デモユーザー（サンプル）'],
  ['好み', 'カジュアル（サンプル）'],
  ['地域', '未設定（サンプル）'],
  ['登録状態', 'この端末のデモデータ'],
];

export default function UserScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <BackButton label="ホーム" />
      <View style={styles.avatar}>
        <Text style={styles.avatarText}>D</Text>
      </View>
      <Text style={styles.title}>ユーザー情報</Text>
      <Text style={styles.notice}>
        以下は画面確認用のサンプルです。実在の人物情報ではありません。
      </Text>
      <View style={styles.card}>
        {demoUser.map(([label, value]) => (
          <View key={label} style={styles.row}>
            <Text style={styles.label}>{label}</Text>
            <Text style={styles.value}>{value}</Text>
          </View>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, paddingTop: 56, paddingHorizontal: 20, paddingBottom: 40, backgroundColor: colors.background },
  avatar: { alignSelf: 'center', marginTop: 38, width: 88, height: 88, borderRadius: 44, justifyContent: 'center', alignItems: 'center', backgroundColor: colors.pink },
  avatarText: { color: colors.surface, fontWeight: '800', fontSize: 36 },
  title: { color: colors.navy, textAlign: 'center', fontSize: 27, fontWeight: '800', marginTop: 14 },
  notice: { color: colors.muted, textAlign: 'center', lineHeight: 22, marginTop: 9, marginBottom: 22 },
  card: { padding: 18, borderRadius: 20, backgroundColor: colors.surface },
  row: { paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: colors.background },
  label: { color: colors.muted, fontSize: 13 },
  value: { color: colors.text, fontWeight: '700', fontSize: 16, marginTop: 4 },
});
