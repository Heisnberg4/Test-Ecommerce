from .cart import Cart

#create context processors so our cart can word on all pages 
def cart(request):
    return {'cart' : Cart(request)}