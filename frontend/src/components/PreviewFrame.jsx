export default function PreviewFrame({ html }) {
  return (
    <div>
      <iframe
        srcDoc={html}
        sandbox="allow-scripts allow-forms allow-same-origin"
        className="w-full h-[600px] border rounded shadow"
      />
    </div>
  );
}

