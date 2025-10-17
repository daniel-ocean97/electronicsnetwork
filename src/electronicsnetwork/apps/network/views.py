from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Contact, Product, NetworkNode
from .serializers import ContactSerializer, ProductSerializer, NetworkNodeSerializer, NetworkNodeCreateSerializer
from .permissions import IsActiveEmployee, IsReadOnlyOrIsActiveEmployee


class ContactViewSet(viewsets.ModelViewSet):
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    permission_classes = [IsActiveEmployee]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['country', 'city', 'email']
    filterset_fields = ['country']
    ordering_fields = ['country', 'city']


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsReadOnlyOrIsActiveEmployee]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'model']
    ordering_fields = ['name', 'release_date']


class NetworkNodeViewSet(viewsets.ModelViewSet):
    queryset = NetworkNode.objects.all()
    permission_classes = [IsReadOnlyOrIsActiveEmployee]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'contact__country', 'contact__city']
    filterset_fields = ['node_type', 'contact__country']
    ordering_fields = ['name', 'created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return NetworkNodeCreateSerializer
        return NetworkNodeSerializer

    def get_queryset(self):
        queryset = NetworkNode.objects.all()
        
        country = self.request.query_params.get('country')
        if country:
            queryset = queryset.filter(contact__country__icontains=country)
        
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(contact__city__icontains=city)
        
        node_type = self.request.query_params.get('node_type')
        if node_type:
            queryset = queryset.filter(node_type=node_type)
        
        return queryset.select_related('contact', 'supplier').prefetch_related('products')