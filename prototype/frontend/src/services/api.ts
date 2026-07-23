import { apiUrl } from '@/src/config/api';

export type AnalysisResult = {
  filename: string;
  image_url: string;
  label: string;
  color: string;
  temp_min: number;
  temp_max: number;
  weather: string;
  scene: string;
  confidence: number;
  created_at: string;
};

export type ClosetItem = AnalysisResult & {
  name: string;
};

export type CoordinateSuggestion = {
  upper: AnalysisResult;
  lower: AnalysisResult;
  temperature: number;
  scene: string;
};

export type Weather = {
  location: string;
  temperature: number;
  description: string;
  condition: string;
};

export type ChatMessage = {
  role: 'user' | 'model';
  text: string;
};

type ApiErrorPayload = {
  error?: string;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(apiUrl(path), options);
  const payload = (await response.json().catch(() => ({}))) as T &
    ApiErrorPayload;
  if (!response.ok) {
    throw new Error(payload.error || 'サーバーとの通信に失敗しました。');
  }
  return payload;
}

export function imageUrl(pathOrUrl: string): string {
  if (/^https?:\/\//i.test(pathOrUrl)) {
    return pathOrUrl;
  }
  return apiUrl(pathOrUrl);
}

export async function analyzePhoto(uri: string): Promise<AnalysisResult> {
  const formData = new FormData();
  formData.append(
    'image',
    {
      uri,
      name: 'closet-photo.jpg',
      type: 'image/jpeg',
    } as unknown as Blob,
  );
  return request<AnalysisResult>('/api/analyze', {
    method: 'POST',
    body: formData,
  });
}

export async function analyzeExisting(
  filename: string,
): Promise<AnalysisResult> {
  return request<AnalysisResult>('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename }),
  });
}

export function getClosetImages(): Promise<ClosetItem[]> {
  return request<ClosetItem[]>('/api/images');
}

export function suggestCoordinate(
  scene: string,
  temperature?: number,
): Promise<CoordinateSuggestion> {
  return request<CoordinateSuggestion>('/api/coordinate/suggest', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scene, temperature }),
  });
}

export function getWeather(
  latitude: number,
  longitude: number,
): Promise<Weather> {
  const query = new URLSearchParams({
    lat: latitude.toString(),
    lon: longitude.toString(),
  });
  return request<Weather>(`/api/weather?${query.toString()}`);
}

export async function sendChat(
  message: string,
  contextType: 'analysis' | 'coordinate',
  context: Record<string, unknown>,
  history: ChatMessage[],
): Promise<string> {
  const payload = await request<{ reply: string }>('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      context_type: contextType,
      context,
      history,
    }),
  });
  return payload.reply;
}
