# loja/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from carrinho.carrinho import Carrinho
from .models import Produto
from .filters import ProdutoFilter


class ListaProdutosView(ListView):
    model = Produto
    template_name = 'lista_produtos.html'
    context_object_name = 'produtos'


class ProdutoDetailView(DetailView):
    model = Produto
    template_name = 'produto_detail.html'
    context_object_name = 'produto'


def lista_produtos_filtrada(request):
    f = ProdutoFilter(request.GET, queryset=Produto.objects.all())
    return render(request, 'lista_produtos_filtrada.html', {'filter': f})


def adicionar_ao_carrinho(request, produto_id):
    if not request.user.is_authenticated:
        messages.error(request, 'Você precisa estar logado para adicionar ao carrinho.')
        return redirect('login')

    produto = get_object_or_404(Produto, id=produto_id)

    if (not produto.disponivel) or (produto.quantidade <= 0):
        messages.error(request, f'O produto "{produto.nome}" não está disponível.')
        return redirect(request.META.get('HTTP_REFERER', 'lista_produtos'))

    carrinho = Carrinho(request)
    carrinho.adicionar(produto=produto)
    messages.success(request, f'"{produto.nome}" foi adicionado ao carrinho.')
    return redirect('ver_carrinho')


@login_required
def ver_carrinho(request):
    carrinho = Carrinho(request)
    return render(request, 'carrinho.html', {'carrinho': carrinho})


@login_required
def remover_do_carrinho(request, produto_id):
    carrinho = Carrinho(request)
    produto = get_object_or_404(Produto, id=produto_id)
    carrinho.remover(produto)
    messages.info(request, f'"{produto.nome}" foi removido do carrinho.')
    return redirect('ver_carrinho')


@login_required
def checkout(request):
    carrinho = Carrinho(request)

    for item in carrinho:
        produto = item['produto']
        quantidade_comprada = item['quantidade']

        if produto.quantidade >= quantidade_comprada:
            produto.quantidade -= quantidade_comprada
            produto.save()
        else:
            messages.error(request, f'O produto "{produto.nome}" não tem estoque suficiente.')
            return redirect('ver_carrinho')

    carrinho.limpar()
    messages.success(request, 'Compra concluída com sucesso!')
    return render(request, 'checkout_concluido.html')
