"""
Serviço de integração com a Google Books API.
Documentação: https://developers.google.com/books/docs/v1/using
"""
import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

GOOGLE_BOOKS_BASE_URL = 'https://www.googleapis.com/books/v1/volumes'
TIMEOUT = 10  # segundos


def buscar_livros(query, max_results=10):
    """
    Busca livros na Google Books API.

    Args:
        query: Termo de busca (título, autor, ISBN).
        max_results: Número máximo de resultados (padrão: 10).

    Returns:
        Lista de dicionários com informações dos livros encontrados.
        Lista vazia em caso de erro.
    """
    params = {
        'q': query,
        'maxResults': min(max_results, 40),
        'langRestrict': 'pt',
    }

    api_key = settings.GOOGLE_BOOKS_API_KEY
    if api_key:
        params['key'] = api_key

    try:
        response = requests.get(
            GOOGLE_BOOKS_BASE_URL,
            params=params,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()

        if 'items' not in data:
            return []

        livros = []
        for item in data['items']:
            info = item.get('volumeInfo', {})
            image_links = info.get('imageLinks', {})

            livros.append({
                'google_id': item.get('id', ''),
                'titulo': info.get('title', 'Sem título'),
                'autores': ', '.join(info.get('authors', ['Desconhecido'])),
                'descricao': info.get('description', ''),
                'isbn': _extrair_isbn(info.get('industryIdentifiers', [])),
                'ano_publicacao': _extrair_ano(info.get('publishedDate', '')),
                'capa_url': image_links.get('thumbnail', ''),
                'paginas': info.get('pageCount', 0),
                'idioma': info.get('language', ''),
                'editora': info.get('publisher', ''),
            })

        return livros

    except requests.exceptions.Timeout:
        logger.warning('Google Books API: timeout na requisição para query=%s', query)
        return []
    except requests.exceptions.ConnectionError:
        logger.error('Google Books API: erro de conexão')
        return []
    except requests.exceptions.HTTPError as e:
        logger.error('Google Books API: erro HTTP %s', e.response.status_code)
        return []
    except (ValueError, KeyError) as e:
        logger.error('Google Books API: erro ao processar resposta — %s', str(e))
        return []


def buscar_livro_por_isbn(isbn):
    """
    Busca um livro específico pelo ISBN na Google Books API.

    Args:
        isbn: Código ISBN do livro.

    Returns:
        Dicionário com informações do livro ou None.
    """
    resultados = buscar_livros(f'isbn:{isbn}', max_results=1)
    return resultados[0] if resultados else None


def _extrair_isbn(identifiers):
    """Extrai o ISBN-13 ou ISBN-10 dos identificadores."""
    for identifier in identifiers:
        if identifier.get('type') == 'ISBN_13':
            return identifier.get('identifier', '')
    for identifier in identifiers:
        if identifier.get('type') == 'ISBN_10':
            return identifier.get('identifier', '')
    return ''


def _extrair_ano(published_date):
    """Extrai o ano de uma data de publicação (formato variável)."""
    if not published_date:
        return None
    try:
        return int(published_date[:4])
    except (ValueError, IndexError):
        return None
