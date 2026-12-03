import React from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";

interface ErrorBoundaryState {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, ErrorBoundaryState> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, message: error.message || "Unexpected rendering error." };
  }

  handleReset = () => {
    this.setState({ hasError: false, message: "" });
  };

  render() {
    if (this.state.hasError) {
      return (
        <div role="alert" className="min-h-[50vh] flex items-center justify-center p-6">
          <div className="tt-card max-w-md w-full p-6 space-y-3 text-center">
            <div className="w-10 h-10 mx-auto rounded bg-[var(--tt-danger-soft)] text-[var(--tt-danger)] flex items-center justify-center">
              <AlertTriangle className="w-5 h-5" />
            </div>
            <h2 className="font-editorial text-xl font-bold">Something went wrong</h2>
            <p className="text-xs text-[var(--tt-muted)] leading-relaxed">{this.state.message}</p>
            <button
              type="button"
              onClick={this.handleReset}
              className="tt-btn-primary px-4 py-2 text-xs inline-flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" /> Try Again
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
