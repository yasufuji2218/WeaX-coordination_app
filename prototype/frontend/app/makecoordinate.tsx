import { useLocalSearchParams } from 'expo-router';
import { useMemo } from 'react';
import { Image, ScrollView, StyleSheet, Text, View } from 'react-native';

import { BackButton } from '@/components/BackButton';
import { ChatPanel } from '@/components/ChatPanel';
import { colors } from '@/constants/theme';
import { CoordinateSuggestion, imageUrl } from '@/src/services/api';

export default function MakeCoordinateScreen() {
  const params = useLocalSearchParams<{ suggestion?: string }>();
  const suggestion = useMemo<CoordinateSuggestion | null>(() => {
    try {
      return params.suggestion ? JSON.parse(params.suggestion) : null;
    } catch {
      return null;
    }
  }, [params.suggestion]);

  if (!suggestion) {
    return (
      <View style={styles.error}>
        <BackButton />
        <Text style={styles.errorText}>提案データを読み込めませんでした。</Text>
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <BackButton label="シーン選択" />
      <Text style={styles.eyebrow}>WEAX STYLING</Text>
      <Text style={styles.title}>今日のコーディネート</Text>
      <Text style={styles.meta}>
        {suggestion.scene}・{Math.round(suggestion.temperature)}℃
      </Text>
      <View style={styles.coordinateCard}>
        <ClothingCard title="UPPER" item={suggestion.upper} />
        <View style={styles.plus}>
          <Text style={styles.plusText}>＋</Text>
        </View>
        <ClothingCard title="LOWER" item={suggestion.lower} />
      </View>
      <ChatPanel contextType="coordinate" context={suggestion} />
    </ScrollView>
  );
}

function ClothingCard({
  title,
  item,
}: {
  title: string;
  item: CoordinateSuggestion['upper'];
}) {
  return (
    <View style={styles.item}>
      <Image source={{ uri: imageUrl(item.image_url) }} style={styles.image} />
      <View style={styles.itemCopy}>
        <Text style={styles.itemEyebrow}>{title}</Text>
        <Text style={styles.itemTitle}>{item.label}</Text>
        <Text style={styles.itemMeta}>{item.color}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, paddingTop: 56, paddingHorizontal: 20, paddingBottom: 44, backgroundColor: colors.background },
  eyebrow: { color: colors.pink, fontWeight: '800', letterSpacing: 2, marginTop: 28 },
  title: { color: colors.navy, fontSize: 28, fontWeight: '800', marginTop: 4 },
  meta: { color: colors.muted, marginTop: 6, marginBottom: 18 },
  coordinateCard: { padding: 14, borderRadius: 26, backgroundColor: colors.surface },
  item: { flexDirection: 'row', alignItems: 'center', borderRadius: 18, overflow: 'hidden', backgroundColor: colors.background },
  image: { width: 140, height: 150, backgroundColor: colors.border },
  itemCopy: { flex: 1, padding: 17 },
  itemEyebrow: { color: colors.pink, fontSize: 11, letterSpacing: 2, fontWeight: '800' },
  itemTitle: { color: colors.text, fontSize: 21, fontWeight: '800', marginTop: 5 },
  itemMeta: { color: colors.muted, marginTop: 3 },
  plus: { alignItems: 'center', paddingVertical: 8 },
  plusText: { color: colors.navy, fontSize: 25, fontWeight: '800' },
  error: { flex: 1, paddingTop: 56, paddingHorizontal: 20, backgroundColor: colors.background },
  errorText: { color: colors.text, marginTop: 30, fontSize: 18 },
});
