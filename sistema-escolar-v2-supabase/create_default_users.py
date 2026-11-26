"""Cria ou atualiza os três acessos iniciais do Sistema Escolar."""
import sqlite3

from autenticacao_standalone import Autenticacao
from database import criar_banco_dados
from paths import DATABASE_PATH


def save_login(cursor, email, password, role, table, reference_id):
    password_hash = Autenticacao.hash_senha(password)
    cursor.execute('SELECT id FROM usuarios WHERE email = ?', (email,))
    existing = cursor.fetchone()
    if existing:
        cursor.execute(
            'UPDATE usuarios SET senha = ?, tipo_usuario = ?, tabela_referencia = ?, id_referencia = ?, ativo = 1 WHERE id = ?',
            (password_hash, role, table, reference_id, existing[0]),
        )
    else:
        cursor.execute(
            'INSERT INTO usuarios (email, senha, tipo_usuario, tabela_referencia, id_referencia) VALUES (?, ?, ?, ?, ?)',
            (email, password_hash, role, table, reference_id),
        )


def user_id(cursor, table, values, update_values):
    email = values[1]
    cursor.execute(f'SELECT id FROM {table} WHERE email = ?', (email,))
    existing = cursor.fetchone()
    if existing:
        assignments = ', '.join(f'{column} = ?' for column in update_values)
        cursor.execute(f'UPDATE {table} SET {assignments} WHERE id = ?', (*update_values.values(), existing[0]))
        return existing[0]
    placeholders = ', '.join('?' for _ in values)
    columns = {
        'funcionarios': 'nome, email, cpf, senha, cargo, setor_id, salario',
        'professores': 'nome, email, cpf, senha, matricula, formacao, especialidade',
        'alunos': 'nome, email, cpf, senha, matricula, data_nascimento, telefone',
    }[table]
    cursor.execute(f'INSERT INTO {table} ({columns}) VALUES ({placeholders})', values)
    return cursor.lastrowid


def main():
    criar_banco_dados()
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()
    try:
        admin_id = user_id(cursor, 'funcionarios', ('Administrador', 'admin@escola', '00000000000', Autenticacao.hash_senha('admin123'), 'Administrador', None, 0), {'nome': 'Administrador', 'senha': Autenticacao.hash_senha('admin123'), 'cargo': 'Administrador'})
        professor_id = user_id(cursor, 'professores', ('Professor', 'professor@escola', '00000000001', Autenticacao.hash_senha('professor123'), 'PROF001', 'Não informado', 'Não informada'), {'nome': 'Professor', 'senha': Autenticacao.hash_senha('professor123')})
        aluno_id = user_id(cursor, 'alunos', ('Aluno', 'aluno@escola', '00000000002', Autenticacao.hash_senha('aluno123'), 'ALN001', None, None), {'nome': 'Aluno', 'senha': Autenticacao.hash_senha('aluno123')})
        save_login(cursor, 'admin@escola', 'admin123', 'admin', 'funcionarios', admin_id)
        save_login(cursor, 'professor@escola', 'professor123', 'professor', 'professores', professor_id)
        save_login(cursor, 'aluno@escola', 'aluno123', 'aluno', 'alunos', aluno_id)
        connection.commit()
        print('Contas padrão criadas ou atualizadas.')
    finally:
        connection.close()


if __name__ == '__main__':
    main()
