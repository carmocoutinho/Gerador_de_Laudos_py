import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PyPDF2 import PdfReader, PdfWriter
from io import BytesIO
import os

def quebra_texto(texto, max_caracteres):
    palavras = texto.split()
    linhas = []
    linha = ""
    for palavra in palavras:
        if len(linha + " " + palavra) <= max_caracteres:
            linha += " " + palavra if linha else palavra
        else:
            linhas.append(linha)
            linha = palavra
    if linha:
        linhas.append(linha)
    return linhas


def gerar_pdf(nome_do_paciente, cns, procedimento, diagnostico, cid, justificativa, profissional_solicitante, data):
    os.makedirs("laudos_gerados", exist_ok=True)
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=A4)

    # Preenchimento dos campos
    can.drawString(50, 700, nome_do_paciente)
    x_cns = 38
    for i, d in enumerate(cns):
        can.drawString(x_cns + i * 17, 675, d)
    can.drawString(220, 545, procedimento)
    can.drawString(50, 430, diagnostico)
    can.drawString(335, 430, cid)      

    linhas = quebra_texto(justificativa, 80)  # 80 é a quantidade máxima de caracteres por linha (ajuste conforme a fonte e largura da caixa)
    y = 280  # altura inicial da primeira linha (ajuste se quiser mais acima ou abaixo)

    for linha in linhas:
        can.drawString(50, y, linha)
        y -= 15  # altura entre linhas (espaçamento vertical)

    can.drawString(50, 212, profissional_solicitante)
    can.drawString(300, 212, data.strftime("%d / %m/ %Y"))
    can.save()
    packet.seek(0)

    modelo = PdfReader("Laudo para procedimentos em APAC.pdf")
    pagina = modelo.pages[0]
    pagina.merge_page(PdfReader(packet).pages[0])
    saida = PdfWriter()
    saida.add_page(pagina)

    saida_nome = f"laudos_gerados/{nome_do_paciente.replace(' ', '_')}.pdf"
    with open(saida_nome, "wb") as f:
        saida.write(f)
    messagebox.showinfo("PDF Gerado", f"Salvo como:\n{saida_nome}")

# === GUI ===
app = tk.Tk()
app.title("Gerador de Laudos APAC")

tk.Label(app, text="Nome do Paciente").pack()
entry_nome_do_paciente = tk.Entry(app, width=50)
entry_nome_do_paciente.pack()

tk.Label(app, text="CNS").pack()
entry_cns = tk.Entry(app, width=50)
entry_cns.pack()

tk.Label(app, text="Procedimento").pack()
entry_procedimento = tk.Entry(app, width=50)
entry_procedimento.pack()

tk.Label(app, text="Diagnóstico").pack()
entry_diagnostico = tk.Entry(app, width=50)
entry_diagnostico.pack()

tk.Label(app, text="CID").pack()
entry_cid = tk.Entry(app, width=50)
entry_cid.pack()

tk.Label(app, text="Justificativa").pack()
entry_justificativa = tk.Entry(app, width=50)
entry_justificativa.pack()

tk.Label(app, text="Médico Profissional Solicitante").pack()
entry_profissional_solicitante = tk.Entry(app, width=50)
entry_profissional_solicitante.pack()

tk.Label(app, text="Data da Solicitação (dd/mm/aaaa)").pack()
entry_data = tk.Entry(app, width=20)
entry_data.pack()

def ao_gerar():
    try:
        data = datetime.strptime(entry_data.get(), "%d/%m/%Y")
        gerar_pdf(
            entry_nome_do_paciente.get(),
            entry_cns.get(),
            entry_procedimento.get(),
            entry_diagnostico.get(),
            entry_cid.get(),
            entry_justificativa.get(),
            entry_profissional_solicitante.get(),
            data
        )
    except Exception as e:
        messagebox.showerror("Erro", str(e))

tk.Button(app, text="Gerar PDF", command=ao_gerar, bg="green", fg="white").pack(pady=10)

app.mainloop()
