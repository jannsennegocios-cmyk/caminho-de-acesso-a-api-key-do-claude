import {staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';

// Fontes ficam em arquivos locais (pasta fontes/ do projeto, copiados para public/ no render).
const carregadas = new Set<string>();
export const usarFonte = (familia: string, arquivo: string | null): string => {
  if (arquivo && !carregadas.has(arquivo)) {
    carregadas.add(arquivo);
    loadFont({family: familia, url: staticFile(arquivo)});
  }
  return `"${familia}", sans-serif`;
};

export type Legenda = {
  fonte: string; cor: string; destaque: string; fundo: string;
  posicao: 'baixo' | 'centro' | 'topo'; tamanho: number; palavras_por_bloco: number; maiusculas: boolean;
  // 'palavras' (padrão): blocos curtos com a palavra falada em destaque.
  // 'frase': a frase da cena (texto_tela, ou a narração) fica no alto durante toda a cena, sem sombra nem contorno.
  modo?: 'palavras' | 'frase';
  palavras_por_pagina?: number;   // modo frase: máximo de palavras por página de texto
  papel?: string;   // modo frase: cor do papel atrás do texto (some em degradê)
};
export type Efeitos = {vinheta: boolean; filtro: string; barra_progresso: boolean; holofote?: boolean};
// layout.texto_area: fração da altura reservada só para o texto no alto (o desenho fica abaixo, sem ser coberto)
export type Layout = {texto_area?: number; fundo?: string};
export type Estilo = {nome: string; legenda: Legenda; efeitos: Efeitos; layout?: Layout};
