import { useState } from "react";
import { Check, Copy } from "lucide-react";

interface CopyButtonProps {
  text: string;
  label?: string;
}

export function CopyButton({ text, label = "Copy" }: CopyButtonProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  return (
    <button
      type="button"
      onClick={() => void handleCopy()}
      aria-label={copied ? "Copied to clipboard" : label}
      className="tt-btn-secondary px-2.5 py-1 text-xs inline-flex items-center gap-1"
    >
      {copied ? <Check className="w-3 h-3 text-[var(--tt-primary)]" /> : <Copy className="w-3 h-3" />}
      <span>{copied ? "Copied" : label}</span>
    </button>
  );
}
