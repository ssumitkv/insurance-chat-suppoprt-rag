import type { ChatMessage } from "@/lib/types";

export function UserMessage({ message }: { message: ChatMessage }) {
  return (
    <div className="flex justify-end max-w-3xl mx-auto w-full">
      <div className="max-w-[80%] rounded-2xl bg-[#EFF6FF] border border-[#DBEAFE] px-4 py-2.5 text-sm text-[#111827] whitespace-pre-wrap break-words">
        {message.content}
      </div>
    </div>
  );
}
