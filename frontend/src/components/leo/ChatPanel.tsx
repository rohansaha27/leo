import { ScrollArea } from '@/components/ui/scroll-area';
import { MessageInput } from './MessageInput';
import { TypingIndicator } from './TypingIndicator';
import type { Message } from '@/types/leo';
import { cn } from '@/lib/utils';

interface ChatPanelProps {
  messages: Message[];
  onSendMessage: (content: string) => void;
  isTyping?: boolean;
}

export function ChatPanel({ messages, onSendMessage, isTyping = false }: ChatPanelProps) {
  return (
    <div className="flex h-full flex-1 flex-col bg-background">
      {/* Messages Area */}
      <ScrollArea className="flex-1">
        <div className="mx-auto max-w-3xl px-4 py-8">
          {messages.length === 0 && !isTyping ? (
            <div className="flex h-[400px] flex-col items-center justify-center text-center">
              <h3 className="text-2xl font-medium">Hello, I'm Leo</h3>
              <p className="mt-2 text-muted-foreground">
                Ask me anything about your documents
              </p>
            </div>
          ) : (
            <div className="space-y-6">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={cn(
                    'flex gap-4',
                    message.role === 'user' ? 'justify-end' : 'justify-start'
                  )}
                >
                  <div
                    className={cn(
                      'max-w-[85%] rounded-2xl px-4 py-3 text-sm',
                      message.role === 'user'
                        ? 'bg-primary text-primary-foreground'
                        : 'bg-secondary text-secondary-foreground'
                    )}
                  >
                    {message.content}
                  </div>
                </div>
              ))}
              {isTyping && <TypingIndicator />}
            </div>
          )}
        </div>
      </ScrollArea>

      {/* Input Area */}
      <div className="border-t border-border p-4">
        <div className="mx-auto max-w-3xl">
          <MessageInput onSend={onSendMessage} />
        </div>
      </div>
    </div>
  );
}
