import { FontAwesome, FontAwesome6 } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import {
  ActivityIndicator,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

import { colors } from '@/constants/theme';
import { useCurrentWeather } from '@/hooks/useCurrentWeather';

const weatherIcons: Record<string, string> = {
  Clear: '☀️',
  Clouds: '☁️',
  Rain: '🌧️',
  Drizzle: '🌦️',
  Thunderstorm: '⚡',
  Snow: '❄️',
  Mist: '🌫️',
  Fog: '🌫️',
};

export default function HomeScreen() {
  const router = useRouter();
  const {
    weather,
    message: weatherMessage,
    loading: weatherLoading,
  } = useCurrentWeather();

  const temperatureParam = weather
    ? { temperature: weather.temperature.toString() }
    : undefined;

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <View style={styles.header}>
        <Text style={styles.eyebrow}>TODAY&apos;S CLOSET</Text>
        <Text style={styles.title}>ようこそ WeaX へ</Text>
        <View style={styles.weatherCard}>
          {weather ? (
            <>
              <Text style={styles.weatherIcon}>
                {weatherIcons[weather.condition] ?? '🌤️'}
              </Text>
              <View>
                <Text style={styles.temperature}>
                  {Math.round(weather.temperature)}℃
                </Text>
                <Text style={styles.weatherCaption}>
                  {weather.location}・{weather.description}
                </Text>
              </View>
            </>
          ) : (
            <>
              {weatherLoading && <ActivityIndicator color={colors.surface} />}
              <Text style={styles.weatherCaption}>{weatherMessage}</Text>
            </>
          )}
        </View>
      </View>

      <View style={styles.menu}>
        <TouchableOpacity
          style={[styles.menuCard, styles.primaryCard]}
          onPress={() =>
            router.push({ pathname: '/coordinate', params: temperatureParam })
          }
        >
          <FontAwesome6 name="shirt" size={56} color={colors.surface} />
          <Text style={styles.primaryTitle}>コーディネートを提案</Text>
          <Text style={styles.primaryText}>シーンと気温から上下を組み合わせます</Text>
        </TouchableOpacity>

        <View style={styles.row}>
          <TouchableOpacity
            style={styles.smallCard}
            onPress={() => router.push('/CameraScreen')}
          >
            <FontAwesome name="camera" size={42} color={colors.pink} />
            <Text style={styles.smallTitle}>服を追加</Text>
            <Text style={styles.smallText}>撮影してAI分析</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.smallCard}
            onPress={() => router.push('/user')}
          >
            <FontAwesome name="user-circle-o" size={42} color={colors.navy} />
            <Text style={styles.smallTitle}>ユーザー情報</Text>
            <Text style={styles.smallText}>デモ情報を表示</Text>
          </TouchableOpacity>
        </View>
      </View>

      <TouchableOpacity style={styles.settings} onPress={() => router.push('/set')}>
        <Text style={styles.settingsText}>設定</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, backgroundColor: colors.background, paddingBottom: 40 },
  header: {
    paddingTop: 68,
    paddingHorizontal: 24,
    paddingBottom: 30,
    borderBottomLeftRadius: 34,
    borderBottomRightRadius: 34,
    backgroundColor: colors.navy,
  },
  eyebrow: {
    color: colors.pinkSoft,
    fontWeight: '700',
    letterSpacing: 2,
    fontSize: 12,
  },
  title: {
    color: colors.surface,
    fontWeight: '800',
    fontSize: 28,
    marginTop: 6,
    marginBottom: 22,
  },
  weatherCard: {
    minHeight: 92,
    padding: 16,
    borderRadius: 18,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 15,
    backgroundColor: 'rgba(255,255,255,0.12)',
  },
  weatherIcon: { fontSize: 44 },
  temperature: { color: colors.surface, fontSize: 30, fontWeight: '800' },
  weatherCaption: { color: colors.pinkSoft, marginTop: 2, flexShrink: 1 },
  menu: { padding: 20, gap: 14 },
  menuCard: { borderRadius: 24, padding: 24 },
  primaryCard: { minHeight: 200, justifyContent: 'center', backgroundColor: colors.pink },
  primaryTitle: { color: colors.surface, fontSize: 23, fontWeight: '800', marginTop: 16 },
  primaryText: { color: colors.pinkSoft, marginTop: 5 },
  row: { flexDirection: 'row', gap: 14 },
  smallCard: {
    flex: 1,
    minHeight: 155,
    padding: 18,
    borderRadius: 20,
    justifyContent: 'center',
    backgroundColor: colors.surface,
  },
  smallTitle: { color: colors.text, fontWeight: '800', fontSize: 16, marginTop: 12 },
  smallText: { color: colors.muted, fontSize: 12, marginTop: 4 },
  settings: { alignSelf: 'center', paddingHorizontal: 30, paddingVertical: 10 },
  settingsText: { color: colors.navy, fontWeight: '700' },
});
