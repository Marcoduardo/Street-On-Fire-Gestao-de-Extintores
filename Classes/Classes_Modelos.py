from sqlalchemy import Column, Integer, String, Date, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class Extintor(Base):
    __tablename__ = 'extintores'

    id = Column(Integer, primary_key=True)
    localizacao = Column(String(255))
    tipo = Column(String(255))
    data_fabricacao = Column(Date)
    peso = Column(String(10))
    pressao = Column(String(10))
    data_validade = Column(Date)
    status = Column(String(50))
    codigo_barras = Column(String(50))
    data_ultima_manutencao = Column(Date)  # Adicione esta linha
    data_proxima_manutencao = Column(Date)  # Adicione esta linha

    def __init__(self, localizacao, tipo, data_fabricacao, peso, pressao, data_validade, status, codigo_barras=None):
        self.localizacao = localizacao
        self.tipo = tipo
        self.data_fabricacao = data_fabricacao
        self.peso = peso
        self.pressao = pressao
        self.data_validade = data_validade
        self.status = status
        self.codigo_barras = codigo_barras

class ChecklistItem(Base):
    __tablename__ = 'checklist_items'

    id = Column(Integer, primary_key=True, autoincrement=True)
    description = Column(String(255))
    checked = Column(Boolean, default=False)
    registro_id = Column(Integer, ForeignKey('registros.id'))

class Registro(Base):
    __tablename__ = 'registros'

    id = Column(Integer, primary_key=True, autoincrement=True)
    extintor_id = Column(String(255))
    tipo = Column(String(255))
    localizacao = Column(String(255))
    status_extintor = Column(String(255))
    responsavel = Column(String(255))
    data_registro = Column(Date)
    data_manutencao = Column(Date)
    validade_manutencao = Column(Date)
    observacoes = Column(String)
    baixa = Column(Boolean, default=False)
    
    checklist_items = relationship('ChecklistItem', backref='registro')

class Responsavel(Base):
    __tablename__ = 'responsaveis'

    id = Column(Integer, primary_key=True)
    nome = Column(String(255), nullable=False)
    matricula = Column(String(255), nullable=False)
    telefone = Column(String(255)) 
    email = Column(String(255)) 
    setor = Column(String(255), nullable=False)

    def __repr__(self):
        return f"<responsavel(nome='{self.nome}', matricula='{self.matricula}', setor='{self.setor}', superior='{self.superior}')>"

class Local(Base):
    __tablename__ = 'locais'  
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)