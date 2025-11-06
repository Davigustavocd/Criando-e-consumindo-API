from flask import Flask, request, render_template, redirect, url_for
from datetime import date
import sqlite3
from sqlite3 import Error

app = Flask(__name__)

DATABASE = 'database/db-produtos.db'

#######################################################
# Função auxiliar de conexão
def get_connection():
    return sqlite3.connect(DATABASE)

#######################################################
# 1. Cadastrar produtos
@app.route('/produtos/cadastrar', methods=['GET', 'POST'])
def cadastrar():
    if request.method == 'POST':
        descricao = request.form['descricao']
        precocompra = request.form['precocompra']
        precovenda = request.form['precovenda']
        datacriacao = date.today()
        mensagem = 'Erro - não cadastrado'

        if descricao and precocompra and precovenda:
            registro = (descricao, precocompra, precovenda, datacriacao)
            try:
                conn = get_connection()
                sql = '''INSERT INTO produtos(descricao, precocompra, precovenda, datacriacao)
                         VALUES(?,?,?,?)'''
                cur = conn.cursor()
                cur.execute(sql, registro)
                conn.commit()
                mensagem = 'Sucesso - cadastrado'
            except Error as e:
                print(e)
            finally:
                conn.close()
            return redirect(url_for('listar'))
    return render_template('cadastrar.html')

#######################################################
# 2. Listar produtos
@app.route('/produtos/listar', methods=['GET'])
def listar():
    try:
        conn = get_connection()
        sql = 'SELECT * FROM produtos'
        cur = conn.cursor()
        cur.execute(sql)
        registros = cur.fetchall()
        return render_template('listar.html', regs=registros)
    except Error as e:
        print(e)
    finally:
        conn.close()

#######################################################
# 3. Alterar produto
@app.route('/produtos/alterar/<int:idproduto>', methods=['GET', 'POST'])
def alterar(idproduto):
    conn = get_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        descricao = request.form['descricao']
        precocompra = request.form['precocompra']
        precovenda = request.form['precovenda']
        try:
            sql = '''UPDATE produtos
                     SET descricao=?, precocompra=?, precovenda=?
                     WHERE idproduto=?'''
            cur.execute(sql, (descricao, precocompra, precovenda, idproduto))
            conn.commit()
        except Error as e:
            print(e)
        finally:
            conn.close()
        return redirect(url_for('listar'))
    else:
        cur.execute('SELECT * FROM produtos WHERE idproduto=?', (idproduto,))
        produto = cur.fetchone()
        conn.close()
        return render_template('alterar.html', produto=produto)

#######################################################
# 4. Excluir produto
@app.route('/produtos/excluir/<int:idproduto>', methods=['GET', 'POST'])
def excluir(idproduto):
    conn = get_connection()
    cur = conn.cursor()
    if request.method == 'POST':
        try:
            sql = 'DELETE FROM produtos WHERE idproduto=?'
            cur.execute(sql, (idproduto,))
            conn.commit()
        except Error as e:
            print(e)
        finally:
            conn.close()
        return redirect(url_for('listar'))
    else:
        cur.execute('SELECT * FROM produtos WHERE idproduto=?', (idproduto,))
        produto = cur.fetchone()
        conn.close()
        return render_template('excluir.html', produto=produto)

#######################################################
# Rota de erro 404
@app.errorhandler(404)
def pagina_nao_encontrada(e):
    return render_template('404.html'), 404

#######################################################
# Execução
if __name__ == '__main__':
    app.run(debug=True)