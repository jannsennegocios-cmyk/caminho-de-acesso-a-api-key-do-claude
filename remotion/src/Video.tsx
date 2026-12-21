import React from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring,
  staticFile, useCurrentFrame, useVideoConfig, Easing,
} from 'remotion';
import {Estilo, usarFonte} from './temas';

export type Cena = {
  n: number; inicio: number; fim: number; duracao: number;
  imagem: string | null; clipe: string | null; movimento: string; texto: string; texto_tela?: string | null;
};
export type Palavra = {w: string; inicio: number; fim: number; c?: number};
export type Timeline = {
  fps: number; largura: number; altura: number; duracao_total: number; estilo: string; titulo: string;
  narracao: string; musica: string | null; musica_volume: number; cenas: Cena[]; palavras: Palavra[];
};
export type VideoProps = {base: string; timeline: Timeline | null; estiloDados?: Estilo; fonteArquivo?: string | null};

const TRANSICAO = 0.4; // segundos de fusão entre cenas
const arq = (base: string, f: string) => staticFile(`${base}/${f}`);

const Visual: React.FC<{cena: Cena; base: string; quadros: number; filtro: string}> = ({cena, base, quadros, filtro}) => {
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
  if (cena.movimento === 'rabisco') {
    // "Animação" gratuita: o desenho treme como animação feita à mão (muda a cada 4 quadros) e aproxima devagar.
    const passo = Math.floor(f / 4);
    const ruido = (k: number) => Math.sin(passo * 12.9898 + k * 78.233 + cena.n * 3.1) * 43758.5453 % 1;
    escala = 1.04 + 0.08 * p + 0.004 * ruido(1);
    x = 0.25 * ruido(2); y = 0.25 * ruido(3); giro = 0.35 * ruido(4);
  }
  const estiloMidia: React.CSSProperties = {
    width: '100%', height: '100%', objectFit: 'cover',
    transform: `scale(${escala}) translate(${x}%, ${y}%) rotate(${giro}deg)`, filter: filtro === 'none' ? undefined : filtro,
  };
  return (
    <AbsoluteFill style={{opacity: entra, overflow: 'hidden'}}>
      {cena.clipe
        ? <OffthreadVideo src={arq(base, cena.clipe)} muted style={{...estiloMidia, transform: undefined}} />
        : cena.imagem ? <Img src={arq(base, cena.imagem)} style={estiloMidia} /> : null}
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

const FraseTopo: React.FC<{cenas: Cena[]; e: Estilo; familia: string}> = ({cenas, e, familia}) => {
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = f / fps;
  const L = e.legenda;
  const cena = cenas.find((c) => t >= c.inicio && t < c.fim);
  if (!cena) return null;
  const texto = cena.texto_tela || cena.texto;
  const escalaTela = Math.min(width, height) / 1080;
  const surge = interpolate(f - Math.round(cena.inicio * fps), [0, 0.35 * fps], [0, 1], {extrapolateRight: 'clamp'});
  const centro = L.posicao === 'centro';
  return (
    <AbsoluteFill style={{justifyContent: centro ? 'center' : 'flex-start', alignItems: 'center',
      paddingTop: centro ? 0 : height * 0.05, paddingLeft: '10%', paddingRight: '10%'}}>
      <div style={{fontFamily: familia, fontSize: L.tamanho * escalaTela, lineHeight: 1.2, textAlign: 'center',
        color: L.cor, background: L.fundo, opacity: surge, transform: `translateY(${(1 - surge) * -12}px)`,
        textTransform: L.maiusculas ? 'uppercase' : 'none'}}>{texto}</div>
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
    <AbsoluteFill style={{background: 'black'}}>
      {timeline.cenas.map((c, i) => {
        const de = Math.round(c.inicio * fps);
        const ultima = i === timeline.cenas.length - 1;
        const dur = Math.round((c.duracao + (ultima ? 0 : TRANSICAO)) * fps);
        return (
          <Sequence key={c.n} from={de} durationInFrames={dur} name={`Cena ${c.n}`}>
            <Visual cena={c} base={base} quadros={dur} filtro={e.efeitos.filtro} />
          </Sequence>
        );
      })}
      {e.efeitos.vinheta && <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />}
      {e.legenda.modo === 'frase'
        ? <FraseTopo cenas={timeline.cenas} e={e} familia={familia} />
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
