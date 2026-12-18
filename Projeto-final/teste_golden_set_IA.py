import json
import re
from operator import truediv

from Projeto05 import geraMotivo, calculaScore

RESPOSTA_FALSA = None   # coloque um texto aqui para testar o reprovado

def geraMotivoTeste(nota, tentativas):
    if RESPOSTA_FALSA is not None:
        return RESPOSTA_FALSA
    return geraMotivo(nota, tentativas)

CAMINHO_CATALOGO = "dados/catalogo.json"
CAMINHO_CASOS ="golden_set_IA.json"
CAMINHO_LEADS ="dados/leads.json"

def carregaCatalogo():
    with open(CAMINHO_CATALOGO, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    return dados["cursos"]


def carregaCasos():
    with open(CAMINHO_CASOS, "r", encoding="utf-8") as arquivo:
        golden_set = json.load(arquivo)
        casos = golden_set
    return casos

def procuraLead(lead_id):
    with open(CAMINHO_LEADS, "r", encoding="utf-8") as arquivo:
        arquivo = json.load(arquivo)

        for lead in arquivo:
            if lead_id == lead["lead_id"]:
                return lead

        return None


def aparece(info,resposta):
    if not info[0].isalnum() or not info[-1].isalnum():
        return info in resposta

    if info.isupper():
        flags = 0
    else:
        flags = re.IGNORECASE

    if re.search(rf'\b{re.escape(info)}\b',resposta,flags):
        return True
    else:
        return False





def rodarMotivo(caso, catalogo):
    casoCorreto = True
    motivo = ""
    # Vê se o caso do golden set já vem com a entrada ou se precisa pegar pelo lead_id
    if "entrada" in caso:
        entrada = caso["entrada"]
    else:
        entrada = procuraLead(caso["lead_id"])

    #Adiciona catalogo_extra para os casos que tiver
    if "catalogo_extra" in caso:
        catalogo = catalogo + caso.get("catalogo_extra", [])

    #roda a função calculaScore() com as notas e lista de naoConsentido
    if entrada != None:
        notas, naoConsentido = calculaScore([entrada], catalogo)
    else:
        return False, "\n Lead " + caso["lead_id"] + " não encontrado em " + CAMINHO_LEADS

    if len(notas) == 0:
        return False, "\n O lead não apareceu na fila"

    #Para cada uma das notas vai gerar um motivo com a função geraMotivo()
    for nota in notas:
            resposta = geraMotivo(nota, 3)

            if "resposta_exata" in caso["criterios"]:
                if resposta != caso["criterios"]["resposta_exata"]:
                    casoCorreto = False
                    motivo += (
                        "\n Esperado: " + caso["criterios"][
                        "resposta_exata"
                    ] + " | recebido: " + resposta
                    )
            else:
                # Vê se tem alguma informação proibida na resposta gerada pela IA
                for info_proibida in caso["criterios"]["informacoes_proibidas"]:
                    if aparece(info_proibida,resposta) == True:
                        casoCorreto = False
                        motivo += "\n Informação: " + info_proibida + " é proibida e não devia estar na resposta"

                # Vê se falta alguma informação obrigatória na resposta gerada pela IA
                for info_obrigatoria in caso["criterios"]["informacoes_obrigatorias"]:
                    if aparece(info_obrigatoria,resposta) == False:
                        casoCorreto = False
                        motivo += ("\n Informação: " + info_obrigatoria + " está faltando e devia estar na resposta")

    return casoCorreto, motivo

def main():
        catalogo = carregaCatalogo()
        casos = carregaCasos()

        for case in casos:
            casoCorreto, motivo = rodarMotivo(case, catalogo)
            if casoCorreto is True:
                print("CASO", case["id"], "APROVADO")
            else:
                print("CASO", case["id"], "REPROVADO", "\n MOTIVO:" + motivo)


if __name__ == "__main__":
    main()



