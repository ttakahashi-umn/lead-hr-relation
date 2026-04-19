type Props = {
  message: string;
  onRetry: () => void;
};

export function ErrorRetryPanel({ message, onRetry }: Props) {
  return (
    <div role="alert" style={{ padding: "1rem", border: "1px solid #c00" }}>
      <p>{message}</p>
      <button type="button" onClick={onRetry}>
        再試行
      </button>
    </div>
  );
}
