import { useEffect, type RefObject } from "react";

/**
 * Focuses the provided search input when `/` or Ctrl+K / Cmd+K is pressed,
 * ignoring keystrokes that originate inside active form inputs or contentEditable elements.
 */
export function useSearchShortcut(inputRef: RefObject<HTMLInputElement | null>): void {
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      const tagName = target?.tagName?.toLowerCase();
      const isEditable =
        tagName === "input" ||
        tagName === "textarea" ||
        tagName === "select" ||
        Boolean(target?.isContentEditable);

      const isSlash = event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey;
      const isCmdOrCtrlK = event.key.toLowerCase() === "k" && (event.metaKey || event.ctrlKey);

      if (isCmdOrCtrlK) {
        event.preventDefault();
        inputRef.current?.focus();
        inputRef.current?.select();
        return;
      }

      if (isSlash && !isEditable) {
        event.preventDefault();
        inputRef.current?.focus();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [inputRef]);
}
