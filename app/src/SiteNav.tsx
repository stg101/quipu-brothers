import './site-nav.css';
export type SitePage='slides'|'reto'|'recorrido'|'metodologia';
const destinations=[
 {id:'slides',label:'Slides',href:'/slides.html#slide-1'},
 {id:'reto',label:'Reto',href:'/#pregunta-1'},
 {id:'recorrido',label:'Recorrido',href:'/recorrido.html#modelo'},
 {id:'metodologia',label:'Metodología',href:'/metodologia.html'},
] as const;
export default function SiteNav({current}:{current:SitePage}){
 return <nav className="site-nav" aria-label="Páginas de Quipu Brothers">{destinations.map(item=><a key={item.id} href={item.href} aria-current={current===item.id?'page':undefined}>{item.label}</a>)}</nav>;
}
