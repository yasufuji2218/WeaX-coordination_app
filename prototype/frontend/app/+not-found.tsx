import { Link } from 'expo-router';
import { StyleSheet, Text, View } from 'react-native';

import { colors } from '@/constants/theme';

export default function NotFoundScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>ページが見つかりません</Text>
      <Link href="/" style={styles.link}>
        デモ開始画面へ戻る
      </Link>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: colors.background },
  title: { color: colors.navy, fontSize: 22, fontWeight: '800' },
  link: { color: colors.pink, marginTop: 18, fontWeight: '700' },
});
