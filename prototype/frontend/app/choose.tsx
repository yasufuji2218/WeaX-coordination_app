import { useRouter } from 'expo-router';
import { useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Image,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

import { BackButton } from '@/components/BackButton';
import { colors } from '@/constants/theme';
import {
  analyzeExisting,
  ClosetItem,
  getClosetImages,
  imageUrl,
} from '@/src/services/api';

export default function ChooseScreen() {
  const router = useRouter();
  const [items, setItems] = useState<ClosetItem[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getClosetImages()
      .then(setItems)
      .catch((error) =>
        Alert.alert(
          '読み込みエラー',
          error instanceof Error ? error.message : '一覧を取得できません。',
        ),
      )
      .finally(() => setLoading(false));
  }, []);

  const openAnalysis = async () => {
    if (!selected) return;
    setLoading(true);
    try {
      const result = await analyzeExisting(selected);
      router.push({
        pathname: '/bunnseki',
        params: { result: JSON.stringify(result) },
      });
    } catch (error) {
      Alert.alert(
        '分析エラー',
        error instanceof Error ? error.message : '分析結果を開けません。',
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <BackButton />
      <Text style={styles.title}>登録済みの服</Text>
      <Text style={styles.description}>タップして分析結果を表示します。</Text>
      {loading && items.length === 0 ? (
        <ActivityIndicator style={styles.loader} size="large" color={colors.pink} />
      ) : (
        <FlatList
          data={items}
          numColumns={2}
          keyExtractor={(item) => item.filename}
          contentContainerStyle={styles.grid}
          ListEmptyComponent={
            <Text style={styles.empty}>
              まだ服がありません。カメラで最初の1着を追加してください。
            </Text>
          }
          renderItem={({ item }) => (
            <TouchableOpacity
              style={[
                styles.item,
                selected === item.filename && styles.selected,
              ]}
              onPress={() => setSelected(item.filename)}
            >
              <Image source={{ uri: imageUrl(item.image_url) }} style={styles.image} />
              <Text style={styles.label} numberOfLines={1}>
                {item.label}・{item.color}
              </Text>
            </TouchableOpacity>
          )}
        />
      )}
      {selected && (
        <TouchableOpacity
          style={styles.openButton}
          onPress={openAnalysis}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color={colors.surface} />
          ) : (
            <Text style={styles.openText}>分析結果を見る</Text>
          )}
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, paddingTop: 56, paddingHorizontal: 18, backgroundColor: colors.background },
  title: { color: colors.navy, fontSize: 27, fontWeight: '800', marginTop: 26 },
  description: { color: colors.muted, marginTop: 5 },
  loader: { flex: 1 },
  grid: { paddingTop: 18, paddingBottom: 110 },
  item: { flex: 1, margin: 6, borderRadius: 16, overflow: 'hidden', borderWidth: 3, borderColor: 'transparent', backgroundColor: colors.surface },
  selected: { borderColor: colors.pink },
  image: { width: '100%', aspectRatio: 1, backgroundColor: colors.border },
  label: { color: colors.text, fontWeight: '700', padding: 10 },
  empty: { color: colors.muted, textAlign: 'center', lineHeight: 24, marginTop: 80 },
  openButton: { position: 'absolute', bottom: 28, right: 22, left: 22, alignItems: 'center', padding: 16, borderRadius: 16, backgroundColor: colors.pink },
  openText: { color: colors.surface, fontWeight: '800', fontSize: 16 },
});
