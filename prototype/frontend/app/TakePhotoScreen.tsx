import { FontAwesome } from '@expo/vector-icons';
import { CameraView, useCameraPermissions } from 'expo-camera';
import { useRouter } from 'expo-router';
import { useRef, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Image,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

import { colors } from '@/constants/theme';
import { analyzePhoto } from '@/src/services/api';

export default function TakePhotoScreen() {
  const router = useRouter();
  const [permission, requestPermission] = useCameraPermissions();
  const cameraRef = useRef<CameraView>(null);
  const [photoUri, setPhotoUri] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  if (!permission) {
    return <View style={styles.permission} />;
  }
  if (!permission.granted) {
    return (
      <View style={styles.permission}>
        <Text style={styles.permissionTitle}>カメラの許可が必要です</Text>
        <Text style={styles.permissionText}>
          服を撮影して分析するため、カメラへのアクセスを許可してください。
        </Text>
        <TouchableOpacity style={styles.permissionButton} onPress={requestPermission}>
          <Text style={styles.buttonText}>カメラを許可</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const takePicture = async () => {
    try {
      const photo = await cameraRef.current?.takePictureAsync({ quality: 0.8 });
      if (photo?.uri) setPhotoUri(photo.uri);
    } catch {
      Alert.alert('撮影エラー', '写真を撮影できませんでした。');
    }
  };

  const usePhoto = async () => {
    if (!photoUri || loading) return;
    setLoading(true);
    try {
      const result = await analyzePhoto(photoUri);
      router.replace({
        pathname: '/bunnseki',
        params: { result: JSON.stringify(result) },
      });
    } catch (error) {
      Alert.alert(
        '分析エラー',
        error instanceof Error ? error.message : '服を分析できませんでした。',
      );
    } finally {
      setLoading(false);
    }
  };

  if (photoUri) {
    return (
      <View style={styles.container}>
        <Image source={{ uri: photoUri }} style={styles.preview} />
        <View style={styles.previewControls}>
          <TouchableOpacity onPress={() => setPhotoUri(null)} style={styles.secondary}>
            <Text style={styles.buttonText}>撮り直す</Text>
          </TouchableOpacity>
          <TouchableOpacity onPress={usePhoto} style={styles.confirm}>
            <Text style={styles.buttonText}>この写真を分析</Text>
          </TouchableOpacity>
        </View>
        {loading && (
          <View style={styles.loading}>
            <ActivityIndicator size="large" color={colors.pink} />
            <Text style={styles.loadingText}>AIが服を分析しています…</Text>
          </View>
        )}
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <CameraView ref={cameraRef} facing="back" style={styles.camera}>
        <View style={styles.cameraControls}>
          <TouchableOpacity onPress={() => router.back()} style={styles.back}>
            <FontAwesome name="arrow-left" size={24} color={colors.surface} />
          </TouchableOpacity>
          <TouchableOpacity
            accessibilityLabel="写真を撮影"
            onPress={takePicture}
            style={styles.shutter}
          />
          <View style={styles.spacer} />
        </View>
      </CameraView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#000000' },
  camera: { flex: 1 },
  permission: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 28,
    backgroundColor: colors.background,
  },
  permissionTitle: { color: colors.navy, fontSize: 24, fontWeight: '800' },
  permissionText: { color: colors.muted, textAlign: 'center', lineHeight: 23, marginVertical: 12 },
  permissionButton: { backgroundColor: colors.pink, borderRadius: 12, padding: 14 },
  preview: { flex: 1, resizeMode: 'contain' },
  previewControls: {
    position: 'absolute',
    bottom: 26,
    left: 20,
    right: 20,
    flexDirection: 'row',
    gap: 12,
  },
  secondary: { flex: 1, alignItems: 'center', padding: 15, borderRadius: 12, backgroundColor: colors.navy },
  confirm: { flex: 1.4, alignItems: 'center', padding: 15, borderRadius: 12, backgroundColor: colors.pink },
  buttonText: { color: colors.surface, fontWeight: '800' },
  loading: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.75)',
  },
  loadingText: { color: colors.surface, marginTop: 14 },
  cameraControls: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    padding: 24,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.45)',
  },
  back: { padding: 10 },
  shutter: { width: 72, height: 72, borderRadius: 36, backgroundColor: colors.surface, borderWidth: 5, borderColor: colors.pink },
  spacer: { width: 44 },
});
