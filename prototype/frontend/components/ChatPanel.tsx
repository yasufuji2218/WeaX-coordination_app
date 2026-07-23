import { useState } from 'react';
import {
  ActivityIndicator,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from 'react-native';

import { colors } from '@/constants/theme';
import { ChatMessage, sendChat } from '@/src/services/api';

type Props = {
  contextType: 'analysis' | 'coordinate';
  context: Record<string, unknown>;
};

export function ChatPanel({ contextType, context }: Props) {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    const text = input.trim();
    if (!text || loading) return;
    const nextMessages: ChatMessage[] = [
      ...messages,
      { role: 'user', text },
    ];
    setMessages(nextMessages);
    setInput('');
    setLoading(true);
    try {
      const reply = await sendChat(text, contextType, context, messages);
      setMessages((current) => [...current, { role: 'model', text: reply }]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: 'model',
          text:
            error instanceof Error
              ? error.message
              : 'ファッション相談を利用できません。',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  if (!open) {
    return (
      <TouchableOpacity style={styles.floatingButton} onPress={() => setOpen(true)}>
        <Text style={styles.floatingText}>💬 相談する</Text>
      </TouchableOpacity>
    );
  }

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.panel}
    >
      <View style={styles.header}>
        <Text style={styles.headerText}>ファッション相談</Text>
        <TouchableOpacity onPress={() => setOpen(false)}>
          <Text style={styles.close}>×</Text>
        </TouchableOpacity>
      </View>
      <FlatList
        data={messages}
        keyExtractor={(_, index) => index.toString()}
        contentContainerStyle={styles.list}
        ListEmptyComponent={
          <Text style={styles.guide}>
            この結果について、合わせ方や着こなしを質問できます。
          </Text>
        }
        renderItem={({ item }) => (
          <View
            style={[
              styles.bubble,
              item.role === 'user' ? styles.userBubble : styles.modelBubble,
            ]}
          >
            <Text
              style={item.role === 'user' ? styles.userText : styles.modelText}
            >
              {item.text}
            </Text>
          </View>
        )}
      />
      {loading && <ActivityIndicator color={colors.navy} />}
      <View style={styles.inputRow}>
        <TextInput
          value={input}
          onChangeText={setInput}
          placeholder="質問を入力"
          editable={!loading}
          style={styles.input}
          onSubmitEditing={submit}
        />
        <TouchableOpacity style={styles.send} onPress={submit} disabled={loading}>
          <Text style={styles.sendText}>送信</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  floatingButton: {
    marginTop: 20,
    alignSelf: 'flex-end',
    paddingHorizontal: 18,
    paddingVertical: 12,
    borderRadius: 24,
    backgroundColor: colors.navy,
  },
  floatingText: { color: colors.surface, fontWeight: '700' },
  panel: {
    marginTop: 20,
    height: 360,
    borderRadius: 16,
    overflow: 'hidden',
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 14,
    backgroundColor: colors.navy,
  },
  headerText: { color: colors.surface, fontWeight: '700', fontSize: 16 },
  close: { color: colors.surface, fontSize: 26, lineHeight: 26 },
  list: { flexGrow: 1, padding: 12 },
  guide: { color: colors.muted, lineHeight: 22 },
  bubble: {
    maxWidth: '84%',
    borderRadius: 16,
    padding: 11,
    marginBottom: 8,
  },
  userBubble: { alignSelf: 'flex-end', backgroundColor: colors.pink },
  modelBubble: { alignSelf: 'flex-start', backgroundColor: colors.background },
  userText: { color: colors.surface },
  modelText: { color: colors.text },
  inputRow: {
    flexDirection: 'row',
    padding: 10,
    borderTopWidth: 1,
    borderTopColor: colors.border,
  },
  input: {
    flex: 1,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 20,
    paddingHorizontal: 14,
    paddingVertical: 8,
  },
  send: {
    marginLeft: 8,
    justifyContent: 'center',
    paddingHorizontal: 14,
    borderRadius: 20,
    backgroundColor: colors.pink,
  },
  sendText: { color: colors.surface, fontWeight: '700' },
});
