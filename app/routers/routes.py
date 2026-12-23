from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.models import (
    Departamento, Trabalhador, Levantamento, RespostaLevantamento,
    NecessidadeFormacao, ValidacaoNecessidade, AcaoFormacao, AcaoNecessidade,
    Sessao, Turma, Inscricao, MaterialPedagogico, FolhaPresencas,
    Presenca, Certificado, Avaliacao, EstadoValidacao,
)
from ..schemas import schemas
from .crud_factory import make_crud_router

router = APIRouter()

# Rotas CRUD genéricas
router.include_router(make_crud_router(Departamento, schemas.DepartamentoCreate, schemas.DepartamentoResponse, "/departamentos", ["Departamentos"]))
router.include_router(make_crud_router(Trabalhador, schemas.TrabalhadorCreate, schemas.TrabalhadorResponse, "/trabalhadores", ["Trabalhadores"]))
router.include_router(make_crud_router(Levantamento, schemas.LevantamentoCreate, schemas.LevantamentoResponse, "/levantamentos", ["Levantamentos"]))
router.include_router(make_crud_router(Turma, schemas.TurmaCreate, schemas.TurmaResponse, "/turmas", ["Turmas"]))
router.include_router(make_crud_router(Sessao, schemas.SessaoCreate, schemas.SessaoResponse, "/sessoes", ["Sessões"]))
router.include_router(make_crud_router(MaterialPedagogico, schemas.MaterialPedagogicoCreate, schemas.MaterialPedagogicoResponse, "/materiais", ["Materiais"]))
router.include_router(make_crud_router(Certificado, schemas.CertificadoCreate, schemas.CertificadoResponse, "/certificados", ["Certificados"]))
router.include_router(make_crud_router(Avaliacao, schemas.AvaliacaoCreate, schemas.AvaliacaoResponse, "/avaliacoes", ["Avaliações"]))


# ---------- Respostas de Levantamento ----------
@router.post("/respostas-levantamento/", response_model=schemas.RespostaLevantamentoResponse, status_code=201, tags=["Levantamentos"])
def criar_resposta(resposta: schemas.RespostaLevantamentoCreate, db: Session = Depends(get_db)):
    db_resposta = RespostaLevantamento(**resposta.model_dump(), data_submissao=datetime.utcnow())
    db.add(db_resposta)
    db.commit()
    db.refresh(db_resposta)
    return db_resposta


@router.get("/respostas-levantamento/", response_model=list[schemas.RespostaLevantamentoResponse], tags=["Levantamentos"])
def listar_respostas(levantamento_id: int = None, db: Session = Depends(get_db)):
    q = db.query(RespostaLevantamento)
    if levantamento_id:
        q = q.filter(RespostaLevantamento.levantamento_id == levantamento_id)
    return q.all()


# ---------- Necessidades de Formação ----------
@router.post("/necessidades/", response_model=schemas.NecessidadeFormacaoResponse, status_code=201, tags=["Necessidades"])
def criar_necessidade(necessidade: schemas.NecessidadeFormacaoCreate, db: Session = Depends(get_db)):
    db_nec = NecessidadeFormacao(**necessidade.model_dump())
    db.add(db_nec)
    db.commit()
    db.refresh(db_nec)
    return db_nec


@router.get("/necessidades/", response_model=list[schemas.NecessidadeFormacaoResponse], tags=["Necessidades"])
def listar_necessidades(resposta_id: int = None, db: Session = Depends(get_db)):
    q = db.query(NecessidadeFormacao)
    if resposta_id:
        q = q.filter(NecessidadeFormacao.resposta_id == resposta_id)
    return q.all()


# ---------- Validação de Necessidades ----------
@router.post("/validacoes/", response_model=schemas.ValidacaoNecessidadeResponse, status_code=201, tags=["Validações"])
def criar_validacao(validacao: schemas.ValidacaoNecessidadeCreate, db: Session = Depends(get_db)):
    db_val = ValidacaoNecessidade(
        **validacao.model_dump(),
        data_validacao=datetime.utcnow(),
    )
    db.add(db_val)
    db.commit()
    db.refresh(db_val)
    return db_val


@router.get("/validacoes/pendentes/", response_model=list[schemas.ValidacaoNecessidadeResponse], tags=["Validações"])
def listar_validacoes_pendentes(validador_id: int = None, db: Session = Depends(get_db)):
    q = db.query(ValidacaoNecessidade).filter(
        ValidacaoNecessidade.estado == EstadoValidacao.PENDENTE
    )
    if validador_id:
        q = q.filter(ValidacaoNecessidade.validador_id == validador_id)
    return q.all()


# ---------- Ações de Formação ----------
@router.post("/acoes/", response_model=schemas.AcaoFormacaoResponse, status_code=201, tags=["Ações de Formação"])
def criar_acao(acao: schemas.AcaoFormacaoCreate, db: Session = Depends(get_db)):
    dados = acao.model_dump(exclude={"necessidade_ids"})
    db_acao = AcaoFormacao(**dados)
    db.add(db_acao)
    db.flush()

    for nec_id in acao.necessidade_ids:
        db.add(AcaoNecessidade(acao_id=db_acao.id, necessidade_id=nec_id))

    db.commit()
    db.refresh(db_acao)
    return db_acao


@router.get("/acoes/", response_model=list[schemas.AcaoFormacaoResponse], tags=["Ações de Formação"])
def listar_acoes(db: Session = Depends(get_db)):
    return db.query(AcaoFormacao).all()


@router.get("/acoes/{acao_id}/", response_model=schemas.AcaoFormacaoResponse, tags=["Ações de Formação"])
def obter_acao(acao_id: int, db: Session = Depends(get_db)):
    acao = db.query(AcaoFormacao).filter(AcaoFormacao.id == acao_id).first()
    if not acao:
        raise HTTPException(status_code=404, detail="Ação não encontrada")
    return acao


# ---------- Inscrições ----------
@router.post("/inscricoes/", response_model=schemas.InscricaoResponse, status_code=201, tags=["Inscrições"])
def criar_inscricao(inscricao: schemas.InscricaoCreate, db: Session = Depends(get_db)):
    db_insc = Inscricao(**inscricao.model_dump(), data_inscricao=datetime.utcnow())
    db.add(db_insc)
    db.commit()
    db.refresh(db_insc)
    return db_insc


@router.get("/inscricoes/", response_model=list[schemas.InscricaoResponse], tags=["Inscrições"])
def listar_inscricoes(turma_id: int = None, db: Session = Depends(get_db)):
    q = db.query(Inscricao)
    if turma_id:
        q = q.filter(Inscricao.turma_id == turma_id)
    return q.all()


# ---------- Folhas de Presenças ----------
@router.post("/folhas-presencas/", response_model=schemas.FolhaPresencasResponse, status_code=201, tags=["Presenças"])
def criar_folha(folha: schemas.FolhaPresencasCreate, db: Session = Depends(get_db)):
    db_folha = FolhaPresencas(**folha.model_dump(), data_registo=datetime.utcnow())
    db.add(db_folha)
    db.commit()
    db.refresh(db_folha)
    return db_folha


@router.post("/presencas/", response_model=schemas.PresencaResponse, status_code=201, tags=["Presenças"])
def registar_presenca(presenca: schemas.PresencaCreate, db: Session = Depends(get_db)):
    db_pres = Presenca(**presenca.model_dump())
    db.add(db_pres)
    db.commit()
    db.refresh(db_pres)
    return db_pres


@router.get("/sessoes/{sessao_id}/presencas/", tags=["Presenças"])
def presencas_por_sessao(sessao_id: int, db: Session = Depends(get_db)):
    folhas = db.query(FolhaPresencas).filter(FolhaPresencas.sessao_id == sessao_id).all()
    return [
        {
            "folha_id": f.id,
            "inscricao_id": f.inscricao_id,
            "presente": f.presenca.presente if f.presenca else None,
            "justificacao": f.presenca.justificacao if f.presenca else None,
        }
        for f in folhas
    ]
