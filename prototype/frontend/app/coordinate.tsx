import {
  FontAwesome5,
  Ionicons,
  MaterialCommunityIcons,
} from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { ReactNode, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

import { BackButton } from '@/components/BackButton';
import { colors } from '@/constants/theme';
import { suggestCoordinate } from '@/src/services/api';

const scenes: { label: string; icon: ReactNode }[] = [
  { label: 'フォーマル', icon: <FontAwesome5 name="user-tie" size={28} color="white" /> },
  { label: 'カジュアル', icon: <Ionicons name="shirt-outline" size={30} color="white" /> },
  { label: 'アウトドア', icon: <MaterialCommunityIcons name="run" size={30} color="white" /> },
  { label: 'ビジネス', icon: <Ionicons name="briefcase" size={30} color="white" /> },
  { label: '通勤', icon: <Ionicons name="train-outline" size={30} color="white" /> },
];

export default function CoordinateScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{ temperature?: string }>();
  const [selected, setSelected] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const parsedTemperature = params.temperature
    ? Number(params.temperature)
    : undefined;
  const temperature = Number.isFinite(parsedTemperature)
    ? parsedTemperature
    : undefined;

  const submit = async () => {
    if (!selected) return;
    setLoading(true);
    try {
      const suggestion = await suggestCoordinate(selected, temperature);
      router.push({
        pathname: '/makecoordinate',
        params: { suggestion: JSON.stringify(suggestion) },
      });
    } catch (error) {
      Alert.alert(
        '提案できませんでした',
        error instanceof Error
          ? `${error.message}\n\nトップスとボトムスを分析・登録してから再度お試しください。`
          : 'コーディネートを提案できません。',
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <BackButton label="ホーム" />
      <Text style={styles.eyebrow}>COORDINATE</Text>
      <Text style={styles.title}>シーンを選んでください</Text>
      <Text style={styles.description}>
        {temperature === undefined
          ? '気温情報なし（20℃として提案）'
          : `現在の気温 ${Math.round(temperature)}℃`}
      </Text>
      <ScrollView contentContainerStyle={styles.grid}>
        {scenes.map((scene) => (
          <TouchableOpacity
            key={scene.label}
            style={[
              styles.scene,
              selected === scene.label && styles.sceneSelected,
            ]}
            onPress={() => setSelected(scene.label)}
          >
            {scene.icon}
            <Text style={styles.sceneText}>{scene.label}</Text>
          </TouchableOpacity>
        ))}
      </ScrollView>
      <TouchableOpacity
        style={[styles.submit, !selected && styles.disabled]}
        onPress={submit}
        disabled={!selected || loading}
      >
        {loading ? (
          <ActivityIndicator color={colors.surface} />
        ) : (
          <Text style={styles.submitText}>コーディネートを提案</Text>
        )}
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, paddingTop: 56, paddingHorizontal: 20, backgroundColor: colors.background },
  eyebrow: { color: colors.pink, fontWeight: '800', letterSpacing: 2, marginTop: 28 },
  title: { color: colors.navy, fontSize: 27, fontWeight: '800', marginTop: 4 },
  description: { color: colors.muted, marginTop: 6 },
  grid: { paddingTop: 24, paddingBottom: 110, flexDirection: 'row', flexWrap: 'wrap', gap: 12 },
  scene: { width: '47.8%', aspectRatio: 1.35, borderRadius: 22, justifyContent: 'center', alignItems: 'center', backgroundColor: colors.navy },
  sceneSelected: { backgroundColor: colors.pink },
  sceneText: { color: colors.surface, fontWeight: '700', marginTop: 9 },
  submit: { position: 'absolute', left: 20, right: 20, bottom: 28, alignItems: 'center', padding: 16, borderRadius: 16, backgroundColor: colors.pink },
  disabled: { opacity: 0.45 },
  submitText: { color: colors.surface, fontWeight: '800', fontSize: 16 },
});
