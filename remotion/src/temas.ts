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
  posicao: 'baixo' | 'centro'; tamanho: number; palavras_por_bloco: number; maiusculas: boolean;
};
export type Efeitos = {vinheta: boolean; filtro: string; barra_progresso: boolean};
export type Estilo = {nome: string; legenda: Legenda; efeitos: Efeitos};
