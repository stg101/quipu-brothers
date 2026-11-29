import { useEffect, useRef } from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const repository = 'https://github.com/stg101/quipu-brothers/blob/master/';

export function documentLink(href: string, path: string) {
  const url = new URL(href, repository + path);
  const filename = decodeURIComponent(url.pathname);
  const local = url.origin === 'https://github.com' && filename.startsWith('/stg101/quipu-brothers/blob/master/');
  const finding = local ? filename.match(/\/(H-0(?:0[1-9]|1[0-6]))-[^/]+\/README\.md$/)?.[1] : undefined;
  const source = finding || (local && filename.endsWith('/Algoritmo.Bootcamp/Algoritmo Detalle.md') ? 'BOOTCAMP' : undefined);
  return { href: url.href, source };
}

export default function MarkdownDocument({ body, path, onSource }: {
  body: string; path: string; onSource: (source: string) => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.closest('dialog')?.scrollTo({ top: 0 }); }, [path]);
  return <div className="source-document" ref={ref}><Markdown remarkPlugins={[remarkGfm]} skipHtml components={{
    table: ({ children }) => <div className="markdown-table-scroll" role="region" aria-label="Tabla del documento" tabIndex={0}><table>{children}</table></div>,
    a: ({ href, children }) => {
      if (!href) return <span>{children}</span>;
      let link;
      try { link = documentLink(href, path); } catch { return <span>{children}</span>; }
      return <a href={link.href} target={link.source ? undefined : '_blank'} rel="noopener noreferrer" onClick={event => {
        if (link.source && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
          event.preventDefault(); onSource(link.source);
        }
      }}>{children}</a>;
    },
  }}>{body}</Markdown></div>;
}
