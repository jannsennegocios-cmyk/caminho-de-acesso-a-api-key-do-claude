import React from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring,
  staticFile, useCurrentFrame, useVideoConfig, Easing,
} from 'remotion';
import {Estilo, usarFonte} from './temas';

export type Cena = {
  n: number; inicio: number; fim: number; duracao: number;
  imagem: string | null; clipe: string | null; movimento: string;
  imagem_b?: string | null; animacao?: string | null; texto: string; texto_tela?: string | null; qr?: boolean;
};
export type Palavra = {w: string; inicio: number; fim: number; c?: number};
export type Timeline = {
  fps: number; largura: number; altura: number; duracao_total: number; estilo: string; titulo: string;
  narracao: string; musica: string | null; musica_volume: number; cenas: Cena[]; palavras: Palavra[]; qr_imagem?: string | null;
};
export type VideoProps = {base: string; timeline: Timeline | null; estiloDados?: Estilo; fonteArquivo?: string | null};

const TRANSICAO = 0.4; // segundos de fusão entre cenas
const arq = (base: string, f: string) => staticFile(`${base}/${f}`);

// Animação por poses: a pose B aparece por cima da A. "mudar": troca uma vez (abrir a porta, acender a luz);
// "alternar" (padrão): vai e volta no ritmo de um gesto (acenar, caminhar, despertador tocando).
const poseB = (f: number, fps: number, quadros: number, modo?: string | null) => {
  const t = f / fps;
  if (modo === 'mudar') return interpolate(f, [quadros * 0.42, quadros * 0.42 + 0.3 * fps], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  if (modo === 'pulsar') return 0.5 - 0.5 * Math.cos((2 * Math.PI * t) / 1.6);   // luz que pulsa, suave
  const ciclo = 0.9;                       // segundos por ida e volta
  const fase = (t % ciclo) / ciclo;
  return fase < 0.5 ? 0 : 1;               // troca seca, como desenho animado à mão
};

// QR Code do Pix no canto inferior direito, do começo do pedido de apoio até o fim do vídeo.
const QrPix: React.FC<{src: string}> = ({src}) => {
  const f = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const k = interpolate(f, [0, 0.4 * fps], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.6))});
  const alto = Math.round(height * 0.324);   // 10% menor que a 1ª versão
  return <AbsoluteFill>
    <Img src={src} style={{position: 'absolute', right: '3%', bottom: '11%', height: alto, opacity: Math.min(1, k * 1.5),
      transform: `scale(${0.6 + 0.4 * k}) rotate(${(1 - k) * -6}deg)`, transformOrigin: '100% 100%',
      filter: 'drop-shadow(0 6px 10px rgba(60,40,20,0.35))'}} />
  </AbsoluteFill>;
};

const Visual: React.FC<{cena: Cena; base: string; quadros: number; filtro: string; areaTopo?: number}> = ({cena, base, quadros, filtro, areaTopo}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = interpolate(f, [0, quadros], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
  const entra = interpolate(f, [0, TRANSICAO * fps], [0, 1], {extrapolateRight: 'clamp'});
  let escala = 1, x = 0;
  if (cena.movimento === 'zoom_in') escala = 1 + 0.15 * p;
  if (cena.movimento === 'zoom_out') escala = 1.15 - 0.15 * p;
  if (cena.movimento === 'pan_dir') { escala = 1.12; x = -5 + 10 * p; }
  if (cena.movimento === 'pan_esq') { escala = 1.12; x = 5 - 10 * p; }
  let y = 0, giro = 0;
  const passo = Math.floor(f / 4);
  const ruido = (k: number) => Math.sin(passo * 12.9898 + k * 78.233 + cena.n * 3.1) * 43758.5453 % 1;
  const ferve = cena.movimento === 'rabisco';
  if (ferve) {
    // "Animação" à mão: as linhas do desenho "fervem" (redesenhadas a cada 4 quadros) e a câmera aproxima devagar.
    escala = 1.02 + 0.06 * p;
    x = 0.12 * ruido(2); y = 0.12 * ruido(3); giro = 0.15 * ruido(4);
  }
  if (cena.movimento === 'parado') escala = 1 + 0.025 * p;   // cena estática: quase parada
  if (cena.qr) x -= 9;   // cenas com o QR Code do Pix: desenho um pouco à esquerda, QR no canto direito
  const estiloMidia: React.CSSProperties = {
    width: '100%', height: '100%', objectFit: 'cover',
    transform: `scale(${escala}) translate(${x}%, ${y}%) rotate(${giro}deg)`,
    filter: [ferve ? `url(#ferve-${cena.n})` : '', filtro === 'none' ? '' : filtro].join(' ').trim() || undefined,
  };
  const semente = Math.floor(Math.abs(ruido(5)) * 1000) % 7;
  return (
    <AbsoluteFill style={areaTopo ? {opacity: entra, overflow: 'hidden', top: `${areaTopo * 100}%`,
      height: `${(1 - areaTopo) * 100}%`, left: `${areaTopo * 50}%`, width: `${(1 - areaTopo) * 100}%`,
      // a faixa de cima fica só para o texto; as bordas do desenho somem no papel
      WebkitMaskImage: 'linear-gradient(to right, transparent, #000 6%, #000 94%, transparent), linear-gradient(to bottom, transparent, #000 7%, #000 93%, transparent)',
      WebkitMaskComposite: 'source-in', maskComposite: 'intersect'} : {opacity: entra, overflow: 'hidden'}}>
      {ferve && <svg width="0" height="0" style={{position: 'absolute'}}>
        <filter id={`ferve-${cena.n}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed={semente} />
          <feDisplacementMap in="SourceGraphic" scale="5" xChannelSelector="R" yChannelSelector="G" />
        </filter>
      </svg>}
      {cena.clipe
        ? <OffthreadVideo src={arq(base, cena.clipe)} muted style={{...estiloMidia, transform: undefined}} />
        : cena.imagem ? <>
            <Img src={arq(base, cena.imagem)} style={estiloMidia} />
            {cena.imagem_b && <Img src={arq(base, cena.imagem_b)} style={{...estiloMidia, position: 'absolute', inset: 0,
              opacity: poseB(f, fps, quadros, cena.animacao)}} />}
          </> : null}
    </AbsoluteFill>
  );
};

const Legendas: React.FC<{palavras: Palavra[]; e: Estilo; familia: string}> = ({palavras, e, familia}) => {
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = f / fps;
  const L = e.legenda;
  // agrupa em blocos (quantidade de palavras do estilo, quebrando na pontuação)
  const blocos: Palavra[][] = [];
  let atual: Palavra[] = [];
  palavras.forEach((p, i) => {
    atual.push(p);
    const trocaCena = i + 1 < palavras.length && palavras[i + 1].c !== p.c;
    if (atual.length >= L.palavras_por_bloco || /[.!?;:,]$/.test(p.w) || trocaCena) { blocos.push(atual); atual = []; }
  });
  if (atual.length) blocos.push(atual);
  const bloco = blocos.find((b, i) => t >= b[0].inicio && t < (blocos[i + 1]?.[0].inicio ?? b[b.length - 1].fim + 0.3)
    && t <= b[b.length - 1].fim + 0.6);
  if (!bloco) return null;
  const vertical = height > width;
  const escalaTela = (Math.min(width, height) / 1080) * (vertical ? 1.25 : 1);
  const surge = spring({frame: f - Math.round(bloco[0].inicio * fps), fps, config: {damping: 14, stiffness: 180}});
  return (
    <AbsoluteFill style={{
      justifyContent: L.posicao === 'centro' ? 'center' : 'flex-end', alignItems: 'center',
      paddingBottom: L.posicao === 'centro' ? 0 : height * (vertical ? 0.24 : 0.09), paddingLeft: '8%', paddingRight: '8%',
    }}>
      <div style={{
        fontFamily: familia, fontSize: L.tamanho * escalaTela, lineHeight: 1.15,
        textAlign: 'center', color: L.cor, background: L.fundo, borderRadius: 18 * escalaTela,
        padding: `${10 * escalaTela}px ${26 * escalaTela}px`, transform: `scale(${0.85 + 0.15 * surge})`,
        textShadow: '0 4px 12px rgba(0,0,0,0.6)', WebkitTextStroke: L.fundo.endsWith(',0)') ? `${3 * escalaTela}px #000` : undefined,
        textTransform: L.maiusculas ? 'uppercase' : 'none',
      }}>
        {bloco.map((p, i) => {
          const falando = t >= p.inicio && t < p.fim + 0.05;
          return (
            <React.Fragment key={i}>
              {i > 0 ? ' ' : null}
              <span style={{color: falando ? L.destaque : L.cor, display: 'inline-block', padding: '0 0.14em',
                transform: falando ? 'scale(1.08)' : 'none'}}>{p.w}</span>
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const FraseTopo: React.FC<{cenas: Cena[]; palavras: Palavra[]; e: Estilo; familia: string}> = ({cenas, palavras, e, familia}) => {
  // O texto narrado aparece INTEIRO no alto, fiel ao roteiro. Cena longa vira páginas, e cada página entra
  // quando o narrador começa a primeira palavra dela.
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = f / fps;
  const L = e.legenda;
  const cena = cenas.find((c) => t >= c.inicio && t < c.fim);
  if (!cena) return null;
  const doCena = palavras.filter((p) => p.c === cena.n);
  const max = L.palavras_por_pagina ?? 20;
  // divide em páginas de tamanho parecido, quebrando de preferência no fim de frase, depois na vírgula
  const paginas: Palavra[][] = [];
  let ini = 0;
  while (ini < doCena.length) {
    const resto = doCena.length - ini;
    if (resto <= max) { paginas.push(doCena.slice(ini)); break; }
    const alvo = ini + Math.round(resto / Math.ceil(resto / max));
    let melhor = -1, nota = -1e9;
    for (let q = Math.max(ini + 5, alvo - 7); q <= Math.min(ini + max, doCena.length - 4, alvo + 7); q++) {
      const w = doCena[q - 1].w;
      const peso = /[.!?:]["”]?$/.test(w) ? 10 : /[,;]$/.test(w) ? 6 : /^(e|ou|mas|que|porque|para|com)$/i.test(doCena[q].w) ? 2 : 0;
      const n = peso - Math.abs(q - alvo) * 0.8;
      if (n > nota) { nota = n; melhor = q; }
    }
    if (melhor < 0) melhor = Math.min(ini + max, doCena.length);
    paginas.push(doCena.slice(ini, melhor)); ini = melhor;
  }
  let k = 0;
  paginas.forEach((pg, i) => { if (i > 0 && t >= pg[0].inicio - 0.1) k = i; });
  const texto = paginas.length ? paginas[k].map((p) => p.w).join(' ') : (cena.texto_tela || cena.texto);
  const inicioPag = k === 0 ? cena.inicio : paginas[k][0].inicio - 0.1;
  const escalaTela = Math.min(width, height) / 1080;
  const reduz = texto.length > 100 ? 0.8 : texto.length > 70 ? 0.9 : 1;
  const surge = interpolate(t - inicioPag, [0, 0.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center'}}>
      {/* o texto fica centralizado na faixa de cima, logo acima do desenho, tenha 1 ou 3 linhas */}
      <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: `${((e.layout?.texto_area ?? 0.3) + 0.05) * 100}%`,
        background: `linear-gradient(to bottom, ${L.papel ?? 'rgba(0,0,0,0)'} 75%, rgba(0,0,0,0))`}} />
      <div style={{position: 'absolute', top: 0, height: height * (e.layout?.texto_area ?? 0.2), display: 'flex',
        alignItems: 'center', justifyContent: 'center', width: '88%', fontFamily: familia,
        fontSize: L.tamanho * escalaTela * reduz, lineHeight: 1.22, textAlign: 'center', color: L.cor,
        opacity: surge, textTransform: L.maiusculas ? 'uppercase' : 'none'}}>{texto}</div>
    </AbsoluteFill>
  );
};

const Barra: React.FC<{cor: string}> = ({cor}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return <AbsoluteFill style={{justifyContent: 'flex-end'}}>
    <div style={{height: 10, width: `${(100 * f) / durationInFrames}%`, background: cor}} />
  </AbsoluteFill>;
};

export const Video: React.FC<VideoProps> = ({base, timeline, estiloDados, fonteArquivo}) => {
  const {fps} = useVideoConfig();
  if (!timeline || !estiloDados) {
    return <AbsoluteFill style={{background: '#111', color: 'white', justifyContent: 'center', alignItems: 'center', fontSize: 50}}>
      Rode scripts/render_remotion.py para carregar um vídeo
    </AbsoluteFill>;
  }
  const e = estiloDados;
  const familia = usarFonte(e.legenda.fonte, fonteArquivo ? `${base}/${fonteArquivo}` : null);
  return (
    <AbsoluteFill style={{background: e.layout?.fundo ?? 'black'}}>
      {timeline.cenas.map((c, i) => {
        const de = Math.round(c.inicio * fps);
        const ultima = i === timeline.cenas.length - 1;
        const dur = Math.round((c.duracao + (ultima ? 0 : TRANSICAO)) * fps);
        return (
          <Sequence key={c.n} from={de} durationInFrames={dur} name={`Cena ${c.n}`}>
            <Visual cena={c} base={base} quadros={dur} filtro={e.efeitos.filtro} areaTopo={e.layout?.texto_area} />
          </Sequence>
        );
      })}
      {e.efeitos.holofote && <AbsoluteFill style={{mixBlendMode: 'screen',
        background: 'radial-gradient(ellipse 55% 60% at 50% 58%, rgba(255,255,255,0.3), rgba(255,255,255,0) 70%)'}} />}
      {e.efeitos.vinheta && <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />}
      {(() => {
        const qrs = timeline.cenas.filter((c) => c.qr);
        if (!timeline.qr_imagem || !qrs.length) return null;
        const de = Math.round(qrs[0].inicio * fps);
        return <Sequence from={de} name="QR Pix"><QrPix src={arq(base, timeline.qr_imagem)} /></Sequence>;
      })()}
      {e.legenda.modo === 'frase'
        ? <FraseTopo cenas={timeline.cenas} palavras={timeline.palavras} e={e} familia={familia} />
        : <Legendas palavras={timeline.palavras} e={e} familia={familia} />}
      {e.efeitos.barra_progresso && <Barra cor={e.legenda.destaque} />}
      <Audio src={arq(base, timeline.narracao)} />
      {timeline.musica && <Audio src={arq(base, timeline.musica)} loop
        volume={(f) => {
          const t = f / fps;
          const falando = timeline.palavras.some((p) => t >= p.inicio - 0.2 && t <= p.fim + 0.3);
          return falando ? timeline.musica_volume : timeline.musica_volume * 2.2;
        }} />}
    </AbsoluteFill>
  );
};
