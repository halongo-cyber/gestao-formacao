from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field

from ..models.models import (
    TipoAvaliacao, EstadoLevantamento, EstadoValidacao, EstadoInscricao
)


# ---------- Departamento ----------
class DepartamentoBase(BaseModel):
    nome: str = Field(..., max_length=200)
    descricao: Optional[str] = None


class DepartamentoCreate(DepartamentoBase):
    pass


class DepartamentoResponse(DepartamentoBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Trabalhador ----------
class TrabalhadorBase(BaseModel):
    nome: str = Field(..., max_length=200)
    email: EmailStr
    cargo: str = Field(..., max_length=200)
    numero_mecanografico: Optional[str] = Field(None, max_length=50)
    ativo: bool = True
    departamento_id: int
    superior_hierarquico_id: Optional[int] = None


class TrabalhadorCreate(TrabalhadorBase):
    pass


class TrabalhadorResponse(TrabalhadorBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Levantamento ----------
class LevantamentoBase(BaseModel):
    ano: int
    titulo: str = Field(..., max_length=300)
    data_inicio: date
    data_fim: date
    estado: EstadoLevantamento = EstadoLevantamento.ABERTO
    descricao: Optional[str] = None


class LevantamentoCreate(LevantamentoBase):
    pass


class LevantamentoResponse(LevantamentoBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Resposta Levantamento ----------
class RespostaLevantamentoBase(BaseModel):
    levantamento_id: int
    trabalhador_id: int


class RespostaLevantamentoCreate(RespostaLevantamentoBase):
    pass


class RespostaLevantamentoResponse(RespostaLevantamentoBase):
    id: int
    data_submissao: datetime

    class Config:
        from_attributes = True


# ---------- Necessidade de Formação ----------
class NecessidadeFormacaoBase(BaseModel):
    area: str = Field(..., max_length=200)
    descricao: str
    objetivos: Optional[str] = None
    prioridade: int = Field(1, ge=1, le=3)


class NecessidadeFormacaoCreate(NecessidadeFormacaoBase):
    resposta_id: int


class NecessidadeFormacaoResponse(NecessidadeFormacaoBase):
    id: int
    resposta_id: int

    class Config:
        from_attributes = True


# ---------- Validação ----------
class ValidacaoNecessidadeBase(BaseModel):
    estado: EstadoValidacao
    parecer: Optional[str] = None


class ValidacaoNecessidadeCreate(ValidacaoNecessidadeBase):
    necessidade_id: int
    validador_id: int


class ValidacaoNecessidadeResponse(ValidacaoNecessidadeBase):
    id: int
    necessidade_id: int
    validador_id: int
    data_validacao: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------- Ação de Formação ----------
class AcaoFormacaoBase(BaseModel):
    codigo: str = Field(..., max_length=50)
    titulo: str = Field(..., max_length=300)
    descricao: Optional[str] = None
    objetivos: Optional[str] = None
    conteudos: Optional[str] = None
    duracao_horas: Optional[float] = None
    modalidade: Optional[str] = None
    estado: str = "planeada"
    departamento_id: Optional[int] = None


class AcaoFormacaoCreate(AcaoFormacaoBase):
    necessidade_ids: List[int] = []


class AcaoFormacaoResponse(AcaoFormacaoBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Sessão ----------
class SessaoBase(BaseModel):
    data: date
    hora_inicio: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    hora_fim: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    local: Optional[str] = None
    formador: Optional[str] = None
    conteudos_abordados: Optional[str] = None
    acao_id: int
    turma_id: Optional[int] = None


class SessaoCreate(SessaoBase):
    pass


class SessaoResponse(SessaoBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Turma ----------
class TurmaBase(BaseModel):
    codigo: str = Field(..., max_length=50)
    nome: Optional[str] = None
    data_inicio: Optional[date] = None
    data_fim: Optional[date] = None
    numero_maximo_formandos: int = 20
    acao_id: int


class TurmaCreate(TurmaBase):
    pass


class TurmaResponse(TurmaBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Inscrição ----------
class InscricaoBase(BaseModel):
    turma_id: int
    trabalhador_id: int


class InscricaoCreate(InscricaoBase):
    pass


class InscricaoResponse(InscricaoBase):
    id: int
    data_inscricao: datetime
    estado: EstadoInscricao

    class Config:
        from_attributes = True


# ---------- Material Pedagógico ----------
class MaterialPedagogicoBase(BaseModel):
    titulo: str = Field(..., max_length=300)
    descricao: Optional[str] = None
    tipo: Optional[str] = None
    url: Optional[str] = None
    ficheiro_path: Optional[str] = None
    acao_id: int


class MaterialPedagogicoCreate(MaterialPedagogicoBase):
    pass


class MaterialPedagogicoResponse(MaterialPedagogicoBase):
    id: int
    data_disponibilizacao: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------- Folha de Presenças ----------
class FolhaPresencasBase(BaseModel):
    sessao_id: int
    inscricao_id: int
    observacoes: Optional[str] = None


class FolhaPresencasCreate(FolhaPresencasBase):
    pass


class FolhaPresencasResponse(FolhaPresencasBase):
    id: int
    data_registo: datetime

    class Config:
        from_attributes = True


# ---------- Presença ----------
class PresencaBase(BaseModel):
    presente: bool = False
    justificacao: Optional[str] = None


class PresencaCreate(PresencaBase):
    folha_id: int
    inscricao_id: int


class PresencaResponse(PresencaBase):
    id: int
    folha_id: int
    inscricao_id: int

    class Config:
        from_attributes = True


# ---------- Certificado ----------
class CertificadoBase(BaseModel):
    numero: str = Field(..., max_length=100)
    data_emissao: date
    apresentacao_final: Optional[float] = None
    horas_frequentadas: Optional[float] = None
    caminho_ficheiro: Optional[str] = None


class CertificadoCreate(CertificadoBase):
    inscricao_id: int
    trabalhador_id: int


class CertificadoResponse(CertificadoBase):
    id: int
    inscricao_id: int
    trabalhador_id: int

    class Config:
        from_attributes = True


# ---------- Avaliação ----------
class AvaliacaoBase(BaseModel):
    tipo: TipoAvaliacao
    data: date
    nota_pre_teste: Optional[float] = None
    nota_pos_teste: Optional[float] = None
    classificacao_conteudos: Optional[int] = Field(None, ge=1, le=5)
    classificacao_formador: Optional[int] = Field(None, ge=1, le=5)
    classificacao_instalacoes: Optional[int] = Field(None, ge=1, le=5)
    classificacao_global: Optional[int] = Field(None, ge=1, le=5)
    comentarios: Optional[str] = None
    aplicacao_pratica: Optional[int] = Field(None, ge=1, le=5)
    impacto_trabalho: Optional[str] = None
    data_avaliacao_transferencia: Optional[date] = None


class AvaliacaoCreate(AvaliacaoBase):
    inscricao_id: int
    trabalhador_id: int


class AvaliacaoResponse(AvaliacaoBase):
    id: int
    inscricao_id: int
    trabalhador_id: int

    class Config:
        from_attributes = True
