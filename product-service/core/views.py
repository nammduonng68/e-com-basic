from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Product
from .permissions import IsAdminOrStaff, IsInternalService
from .serializers import CategorySerializer, ProductSerializer


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "product-service"})


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [AllowAny()]
        # Allow both admin/staff and internal services to create/update/delete
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminOrStaff()]


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.filter(is_deleted=False).select_related("category")
        category_id = self.request.query_params.get("category")
        search = self.request.query_params.get("search")
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        ordering = self.request.query_params.get("ordering", "-created_at")

        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search))
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        if ordering.lstrip("-") in {"created_at", "updated_at", "price", "name", "stock"}:
            queryset = queryset.order_by(ordering)

        return queryset
    
    def get_serializer_context(self):
        """Add context to skip review fetching for list views"""
        context = super().get_serializer_context()
        # Skip reviews for list views to avoid N+1 problem
        if self.action == 'list':
            context['skip_reviews'] = True
        return context

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [AllowAny()]
        if self.action in {"reserve", "release"}:
            return [IsAuthenticated(), IsInternalService()]
        # Allow both admin/staff and internal services to create/update/delete
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminOrStaff()]

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save(update_fields=["is_deleted", "updated_at"])

    @action(detail=True, methods=["post"])
    def reserve(self, request, pk=None):
        product = self.get_object()
        quantity = int(request.data.get("quantity", 1))

        if quantity <= 0:
            return Response({"detail": "Quantity must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)
        if product.stock < quantity:
            return Response({"detail": "Not enough stock"}, status=status.HTTP_400_BAD_REQUEST)

        product.stock -= quantity
        product.save(update_fields=["stock", "updated_at"])
        return Response({"product_id": product.id, "stock": product.stock})

    @action(detail=True, methods=["post"])
    def release(self, request, pk=None):
        product = self.get_object()
        quantity = int(request.data.get("quantity", 1))

        if quantity <= 0:
            return Response({"detail": "Quantity must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)

        product.stock += quantity
        product.save(update_fields=["stock", "updated_at"])
        return Response({"product_id": product.id, "stock": product.stock})
