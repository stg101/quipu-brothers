import { useEffect, useRef } from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const repository = 'https://github.com/stg101/quipu-brothers/blob/master/';

export function documentLink(href: string, path: string) {
  const url = new URL(href, repository + path);
  const filename = decodeURIComponent(url.pathname);
  const local = url.origin === 'https://github.com' && filename.startsWith('/stg101/quipu-brothers/blob/master/');
  const finding = local ? filename.match(/\/(H-0(?:0[1-9]|1[0-7]))-[^/]+\/README\.md$/)?.[1] : undefined;
  const noteNames: Record<string, string> = { 'clusters-y-similares-ejecutados.md':'SIMILARES', 'catalogo-de-compatibilidad-con-el-modelo.md':'REPARTOS', 'perfiles-parciales-y-datos-danados.md':'PARCIALES', 'cobertura-integral-del-modelo.md':'COBERTURA', 'separadores-y-pareja-final.md':'SEPARADORES', 'metodologia-de-trabajo.md':'METODOLOGIA' };
  const note = local && filename.includes('/recursos/equipo/notas/') ? noteNames[filename.split('/').pop() || ''] : undefined;
  const relative = local ? filename.slice('/stg101/quipu-brothers/blob/master/'.length) : '';
  const project = ({ 'BASES.md':'BASES', 'README.md':'README', 'AGENTS.md':'GUIA', 'recursos/equipo/hallazgos/README.md':'REGISTRO', 'recursos/equipo/hallazgos/PLANTILLA.md':'PLANTILLA' } as Record<string,string>)[relative];
  const source = finding || note || project || (local && filename.endsWith('/Algoritmo.Bootcamp/Algoritmo Detalle.md') ? 'BOOTCAMP' : undefined);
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
