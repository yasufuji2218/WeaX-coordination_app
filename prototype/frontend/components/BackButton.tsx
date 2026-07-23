import { useRouter } from 'expo-router';
import { StyleSheet, Text, TouchableOpacity } from 'react-native';

import { colors } from '@/constants/theme';

type Props = {
  label?: string;
};

export function BackButton({ label = '戻る' }: Props) {
  const router = useRouter();
  return (
    <TouchableOpacity
      accessibilityRole="button"
      onPress={() => router.back()}
      style={styles.button}
    >
      <Text style={styles.text}>‹ {label}</Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  button: {
    alignSelf: 'flex-start',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 10,
    backgroundColor: colors.navy,
  },
  text: {
    color: colors.surface,
    fontWeight: '700',
  },
});
