import enum

from sqlalchemy import (
    Column, Integer, String, Text, Date, DateTime, Boolean,
    ForeignKey, Enum, UniqueConstraint, Numeric
)
from sqlalchemy.orm import relationship

from ..database import Base


class TipoAvaliacao(str, enum.Enum):
    APRENDIZAGENS = "aprendizagens"
    SATISFACAO = "satisfacao"
    TRANSFERENCIA = "transferencia"


class EstadoLevantamento(str, enum.Enum):
    ABERTO = "aberto"
    FECHADO = "fechado"


class EstadoValidacao(str, enum.Enum):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    REJEITADO = "rejeitado"


class EstadoInscricao(str, enum.Enum):
    INSCRITO = "inscrito"
    CONFIRMADO = "confirmado"
    CANCELADO = "cancelado"
    CONCLUIDO = "concluido"


class Departamento(Base):
    __tablename__ = "departamentos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False, unique=True)
    descricao = Column(Text)

    trabalhadores = relationship("Trabalhador", back_populates="departamento")
    acoes_formacao = relationship("AcaoFormacao", back_populates="departamento")


class Trabalhador(Base):
    __tablename__ = "trabalhadores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False)
    email = Column(String(200), nullable=False, unique=True)
    cargo = Column(String(200), nullable=False)
    numero_mecanografico = Column(String(50), unique=True)
    ativo = Column(Boolean, default=True)

    departamento_id = Column(Integer, ForeignKey("departamentos.id"), nullable=False)
    superior_hierarquico_id = Column(Integer, ForeignKey("trabalhadores.id"), nullable=True)

    departamento = relationship("Departamento", back_populates="trabalhadores")
    superior_hierarquico = relationship(
        "Trabalhador", remote_side=[id], backref="subordinados"
    )

    respostas_levantamento = relationship("RespostaLevantamento", back_populates="trabalhador")
    validacoes = relationship(
        "ValidacaoNecessidade",
        foreign_keys="ValidacaoNecessidade.validador_id",
        back_populates="validador",
    )
    inscricoes = relationship("Inscricao", back_populates="trabalhador")
    certificados = relationship("Certificado", back_populates="trabalhador")
    avaliacoes = relationship("Avaliacao", back_populates="trabalhador")


class Levantamento(Base):
    __tablename__ = "levantamentos"

    id = Column(Integer, primary_key=True, index=True)
    ano = Column(Integer, nullable=False, unique=True)
    titulo = Column(String(300), nullable=False)
    data_inicio = Column(Date, nullable=False)
    data_fim = Column(Date, nullable=False)
    estado = Column(Enum(EstadoLevantamento), default=EstadoLevantamento.ABERTO)
    descricao = Column(Text)

    respostas = relationship("RespostaLevantamento", back_populates="levantamento")


class RespostaLevantamento(Base):
    __tablename__ = "respostas_levantamento"
    __table_args__ = (
        UniqueConstraint("levantamento_id", "trabalhador_id", name="uq_resposta_levantamento_trabalhador"),
    )

    id = Column(Integer, primary_key=True, index=True)
    data_submissao = Column(DateTime, nullable=False)

    levantamento_id = Column(Integer, ForeignKey("levantamentos.id"), nullable=False)
    trabalhador_id = Column(Integer, ForeignKey("trabalhadores.id"), nullable=False)

    levantamento = relationship("Levantamento", back_populates="respostas")
    trabalhador = relationship("Trabalhador", back_populates="respostas_levantamento")
    necessidades = relationship("NecessidadeFormacao", back_populates="resposta")


class NecessidadeFormacao(Base):
    __tablename__ = "necessidades_formacao"

    id = Column(Integer, primary_key=True, index=True)
    area = Column(String(200), nullable=False)
    descricao = Column(Text, nullable=False)
    objetivos = Column(Text)
    prioridade = Column(Integer, default=1)  # 1=baixa, 2=media, 3=alta

    resposta_id = Column(Integer, ForeignKey("respostas_levantamento.id"), nullable=False)

    resposta = relationship("RespostaLevantamento", back_populates="necessidades")
    validacao = relationship("ValidacaoNecessidade", back_populates="necessidade", uselist=False)
    acoes = relationship("AcaoFormacao", secondary="acao_necessidade", back_populates="necessidades")


class ValidacaoNecessidade(Base):
    __tablename__ = "validacoes_necessidade"

    id = Column(Integer, primary_key=True, index=True)
    estado = Column(Enum(EstadoValidacao), default=EstadoValidacao.PENDENTE)
    parecer = Column(Text)
    data_validacao = Column(DateTime)

    necessidade_id = Column(Integer, ForeignKey("necessidades_formacao.id"), nullable=False, unique=True)
    validador_id = Column(Integer, ForeignKey("trabalhadores.id"), nullable=False)

    necessidade = relationship("NecessidadeFormacao", back_populates="validacao")
    validador = relationship(
        "Trabalhador", foreign_keys=[validador_id], back_populates="validacoes"
    )


class AcaoFormacao(Base):
    __tablename__ = "acoes_formacao"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), nullable=False, unique=True)
    titulo = Column(String(300), nullable=False)
    descricao = Column(Text)
    objetivos = Column(Text)
    conteudos = Column(Text)
    duracao_horas = Column(Numeric(5, 1))
    modalidade = Column(String(100))  # presencial, e-learning, b-learning
    estado = Column(String(50), default="planeada")  # planeada, em_curso, concluida, cancelada

    departamento_id = Column(Integer, ForeignKey("departamentos.id"))

    departamento = relationship("Departamento", back_populates="acoes_formacao")
    necessidades = relationship("NecessidadeFormacao", secondary="acao_necessidade", back_populates="acoes")
    sessoes = relationship("Sessao", back_populates="acao")
    turmas = relationship("Turma", back_populates="acao")
    materiais = relationship("MaterialPedagogico", back_populates="acao")


class AcaoNecessidade(Base):
    __tablename__ = "acao_necessidade"

    acao_id = Column(Integer, ForeignKey("acoes_formacao.id"), primary_key=True)
    necessidade_id = Column(Integer, ForeignKey("necessidades_formacao.id"), primary_key=True)


class Sessao(Base):
    __tablename__ = "sessoes"

    id = Column(Integer, primary_key=True, index=True)
    data = Column(Date, nullable=False)
    hora_inicio = Column(String(5), nullable=False)  # HH:MM
    hora_fim = Column(String(5), nullable=False)     # HH:MM
    local = Column(String(300))
    formador = Column(String(200))
    conteudos_abordados = Column(Text)

    acao_id = Column(Integer, ForeignKey("acoes_formacao.id"), nullable=False)
    turma_id = Column(Integer, ForeignKey("turmas.id"))

    acao = relationship("AcaoFormacao", back_populates="sessoes")
    turma = relationship("Turma", back_populates="sessoes")
    folhas_presenca = relationship("FolhaPresencas", back_populates="sessao")


class Turma(Base):
    __tablename__ = "turmas"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), nullable=False, unique=True)
    nome = Column(String(200))
    data_inicio = Column(Date)
    data_fim = Column(Date)
    numero_maximo_formandos = Column(Integer, default=20)

    acao_id = Column(Integer, ForeignKey("acoes_formacao.id"), nullable=False)

    acao = relationship("AcaoFormacao", back_populates="turmas")
    sessoes = relationship("Sessao", back_populates="turma")
    inscricoes = relationship("Inscricao", back_populates="turma")


class Inscricao(Base):
    __tablename__ = "inscricoes"
    __table_args__ = (
        UniqueConstraint("turma_id", "trabalhador_id", name="uq_inscricao_turma_trabalhador"),
    )

    id = Column(Integer, primary_key=True, index=True)
    data_inscricao = Column(DateTime, nullable=False)
    estado = Column(Enum(EstadoInscricao), default=EstadoInscricao.INSCRITO)

    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False)
    trabalhador_id = Column(Integer, ForeignKey("trabalhadores.id"), nullable=False)

    turma = relationship("Turma", back_populates="inscricoes")
    trabalhador = relationship("Trabalhador", back_populates="inscricoes")
    presencas = relationship("Presenca", back_populates="inscricao")
    certificado = relationship("Certificado", back_populates="inscricao", uselist=False)
    avaliacoes = relationship("Avaliacao", back_populates="inscricao")


class MaterialPedagogico(Base):
    __tablename__ = "materiais_pedagogicos"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(300), nullable=False)
    descricao = Column(Text)
    tipo = Column(String(100))  # documento, video, apresentacao, link
    url = Column(String(500))
    ficheiro_path = Column(String(500))
    data_disponibilizacao = Column(DateTime)

    acao_id = Column(Integer, ForeignKey("acoes_formacao.id"), nullable=False)

    acao = relationship("AcaoFormacao", back_populates="materiais")


class FolhaPresencas(Base):
    __tablename__ = "folhas_presencas"
    __table_args__ = (
        UniqueConstraint("sessao_id", "inscricao_id", name="uq_folha_sessao_inscricao"),
    )

    id = Column(Integer, primary_key=True, index=True)
    data_registo = Column(DateTime, nullable=False)
    observacoes = Column(Text)

    sessao_id = Column(Integer, ForeignKey("sessoes.id"), nullable=False)
    inscricao_id = Column(Integer, ForeignKey("inscricoes.id"), nullable=False)

    sessao = relationship("Sessao", back_populates="folhas_presenca")
    inscricao = relationship("Inscricao")
    presenca = relationship("Presenca", back_populates="folha", uselist=False)


class Presenca(Base):
    __tablename__ = "presencas"

    id = Column(Integer, primary_key=True, index=True)
    presente = Column(Boolean, default=False)
    justificacao = Column(Text)

    folha_id = Column(Integer, ForeignKey("folhas_presencas.id"), nullable=False, unique=True)
    inscricao_id = Column(Integer, ForeignKey("inscricoes.id"), nullable=False)

    folha = relationship("FolhaPresencas", back_populates="presenca")
    inscricao = relationship("Inscricao", back_populates="presencas")


class Certificado(Base):
    __tablename__ = "certificados"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(100), nullable=False, unique=True)
    data_emissao = Column(Date, nullable=False)
    apresentacao_final = Column(Numeric(4, 2))  # nota de 0 a 20
    horas_frequentadas = Column(Numeric(5, 1))
    caminho_ficheiro = Column(String(500))

    inscricao_id = Column(Integer, ForeignKey("inscricoes.id"), nullable=False, unique=True)
    trabalhador_id = Column(Integer, ForeignKey("trabalhadores.id"), nullable=False)

    inscricao = relationship("Inscricao", back_populates="certificado")
    trabalhador = relationship("Trabalhador", back_populates="certificados")


class Avaliacao(Base):
    __tablename__ = "avaliacoes"

    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(Enum(TipoAvaliacao), nullable=False)
    data = Column(Date, nullable=False)

    # aprendizagens
    nota_pre_teste = Column(Numeric(4, 2))
    nota_pos_teste = Column(Numeric(4, 2))

    # satisfacao (1-5)
    classificacao_conteudos = Column(Integer)
    classificacao_formador = Column(Integer)
    classificacao_instalacoes = Column(Integer)
    classificacao_global = Column(Integer)
    comentarios = Column(Text)

    # transferencia de conhecimentos
    aplicacao_pratica = Column(Integer)  # 1-5
    impacto_trabalho = Column(Text)
    data_avaliacao_transferencia = Column(Date)

    inscricao_id = Column(Integer, ForeignKey("inscricoes.id"), nullable=False)
    trabalhador_id = Column(Integer, ForeignKey("trabalhadores.id"), nullable=False)

    inscricao = relationship("Inscricao", back_populates="avaliacoes")
    trabalhador = relationship("Trabalhador", back_populates="avaliacoes")
