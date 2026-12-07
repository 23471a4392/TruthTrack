import React from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";

interface ErrorBoundaryState {
  hasError: boolean;
  message: string;
}

interface ErrorBoundaryProps {
  children: React.ReactNode;
  fallbackTitle?: string;
}

export class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, message: error?.message || "An unexpected UI error occurred." };
  }

  componentDidCatch(_error: Error, _info: React.ErrorInfo): void {
    // Error details remain isolated from external telemetry by default.
  }

  private handleReset = (): void => {
    this.setState({ hasError: false, message: "" });
  };

  render() {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          className="min-h-[260px] flex items-center justify-center p-6"
        >
          <div className="tt-card max-w-md w-full p-6 text-center space-y-4">
            <div className="w-10 h-10 mx-auto rounded-full bg-[var(--tt-danger-soft)] text-[var(--tt-danger)] flex items-center justify-center">
              <AlertTriangle className="w-5 h-5" aria-hidden="true" />
            </div>
            <div className="space-y-1">
              <h2 className="font-editorial text-xl font-bold text-[var(--tt-text)]">
                {this.props.fallbackTitle || "Something went wrong"}
              </h2>
              <p className="text-xs text-[var(--tt-muted)] break-words">
                {this.state.message}
              </p>
            </div>
            <button
              type="button"
              onClick={this.handleReset}
              className="tt-btn-primary px-4 py-2 text-xs inline-flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Try again
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
