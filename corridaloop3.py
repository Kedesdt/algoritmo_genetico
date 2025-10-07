import pygame
from jogocorrida import *
import shelve, os, time


POP = 50
QUANTI = 5
FPS = 30
SAIDAX = 400
SAIDAY = 50
#SAIDAX = 700
#SAIDAY = 150
PPC = 0.1
limiteDemora = 100

def salvaMelhor(melhor):

    db = shelve.open("db")
    db['melhor'] = melhor
    db.close()
def carregaMelhor():

    try:
        db = shelve.open("db")
        melhor = db['melhor']
        db.close()
    except:
        return None
    return melhor
def main():

    os.chdir('C:\\Users\\kdtorres\\Documents\\programacao\\Python\\jogocorrida - Cópia')

    #nomePista = 'pistanova.png'
    nomePista = str(input("Nome da pista?\n"))
    angulo = 270
    gen = 0
    minimo = None
    tempo = 0
    tamanho = POP
    terminou = False
    pygame.init()
    clock = pygame.time.Clock()

    pista = Pista(nomePista, 270)
    carros = []

    pop = Populacao(pista, SAIDAX, SAIDAY, POP, 270)
    pista.tempo = 0
    time.sleep(10)
    m = carregaMelhor()
    if not m == None:
        pop.pop[0] = m
    """
    for i in range(POP):

        carros.append(Carro(i, pista, 400, 50, 270))
    for i in carros:
        i.velocidade = 1
    """
    sair = False
    rapido = True
    q = QUANTI
    #while not sair:
    while not sair:
        pontmin = None
        ID = 0
        devagar = False
        verificado = False
        rapido = True
        if q > len(pop.pop):
            q = len(pop.pop)
        for j in range(0, len(pop.pop), q):
            pista.tempo = 0
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        sair = True
                pista.desenha()
                vivos = False
                if not verificado:
                    t = time.time()
                for i in range(j, j + q):
                    if i >= len(pop.pop):
                        break
                    if pop.pop[i].vivo:
                        pop.pop[i].feedForward()
                        pop.pop[i].atualizaPos()
                        pop.pop[i].desenhaCarrinho()
                        pop.pop[i].desenha = False
                        vivos = True
                        if pontmin == None:
                            pontmin = pop.pop[i].pontuacao
                            ID = i
                            #i.desenhaRede(200, 200, 300, 100)
                        if pop.pop[i].pontuacao < pontmin and not pop.pop[i].pontuacao == -1:
                            pontmin = pop.pop[i].pontuacao
                            ID = i

                            #i.desenhaRede(200, 200, 300, 100)
                        if pop.pop[i].pontuacaoAnterior < 10:
                            # print("Terminou!!!")
                            pop.pop[i].terminou = True
                            pop.pop[i].tempo = pista.tempo
                            terminou = True
                    else:
                        pop.pop[i].desenhaCarrinho()
                        if ID == i:
                            pontmin = None
                #pop.pop[ID].desenha = True
                pop.pop[0].desenhaCarrinho()
                pop.pop[ID].desenhaRede(110, 90, 300, 250)
                temp = pop.pop[ID].imagemPy
                pop.pop[ID].imagemPy = pista.carrinhoLaranja
                pop.pop[ID].desenhaCarrinho()
                pop.pop[ID].imagemPy = temp
                pop.pop[ID].desenhaCoroa()

                if not verificado:
                    delta = time.time() - t
                    print(delta, end = ' ')
                    verificado = True
                    if delta > 0.8 / FPS:
                        devagar = True
                        rapido = False
                        print('devagar')
                    else:
                        devagar = False
                        print('rapido')

                pista.tempo += 1
                pygame.display.update()

                clock.tick(FPS)
                if not vivos:
                    print('geração', end = ' ')
                    print(gen, end = ' ')
                    print('de', end=' ')
                    print(j, end=' ')
                    print('à', end=' ')
                    print(j + q, end=' ')
                    print(':', end=' ')
                    for k in range(j , j + q):
                        if k >= len(pop.pop):
                            break
                        print(pop.pop[k].pontuacao, end = ' ')
                    print()
                    break
                if sair:
                    break
            if sair:
                break

        if not pop.verificaVivos():
            print("Geração:", end=' ')
            print(gen, end = ' ')
            print("Tamanho:", end=' ')
            print(tamanho)
            
            pista.tempo = 0
            melhores = pop.verificaMelhores(PPC) #verifica melhor
            #salvaMelhor(melhores[0])
            pop.verificaMelhor()
            if minimo == None:
                minimo = pop.melhor.pontuacaoAnterior
                n2 = 0
            else:
                if minimo > pop.melhor.pontuacaoAnterior:
                    minimo = pop.melhor.pontuacaoAnterior
                    n2 = 0
                else:
                    n2 += 1
                    if n2 > limiteDemora:
                        #pop.melhor.cerebro.muta(pop.ninos, PPC)
                        minimo=None
                        n2=0

                        print('Limite demora ativado')

            
            #pop = Populacao(pista, SAIDAX, SAIDAY, POP, 270, modelo=pop.melhor)  # Cria nova população
            pop = Populacao(pista, SAIDAX, SAIDAY, tamanho, 270, modelo = melhores, taxa = PPC)  # Cria nova população
            #print('Todos mortos')

            if terminou:
                if tamanho > 10:
                    tamanho = int(tamanho * 0.9)
                elif tamanho > 2:
                    tamanho = int(tamanho - 1)
                else:
                    tamanho = 2

            gen += 1
            if rapido:
                q = int(q * (1/delta)/FPS)
                print('Rapido')
            if devagar:
                q = int(q * 0.9)
                if q < 1:
                    q = 1
                print('Devagar')



    pygame.quit()
    quit()

if __name__ == '__main__':
    main()
