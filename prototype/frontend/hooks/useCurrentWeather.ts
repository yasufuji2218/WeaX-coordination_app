import * as Location from 'expo-location';
import { useEffect, useState } from 'react';

import { getWeather, Weather } from '@/src/services/api';

export function useCurrentWeather() {
  const [weather, setWeather] = useState<Weather | null>(null);
  const [message, setMessage] = useState('天気を取得しています…');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    const load = async () => {
      try {
        const permission = await Location.requestForegroundPermissionsAsync();
        if (permission.status !== 'granted') {
          throw new Error('位置情報が許可されていません。');
        }
        const location = await Location.getCurrentPositionAsync({});
        const result = await getWeather(
          location.coords.latitude,
          location.coords.longitude,
        );
        if (active) setWeather(result);
      } catch (error) {
        if (active) {
          setMessage(
            error instanceof Error ? error.message : '天気を取得できません。',
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    load();
    return () => {
      active = false;
    };
  }, []);

  return { weather, message, loading };
}
