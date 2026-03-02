class CartItem {
  final int menuItemId;
  final String name;
  final int price;
  int quantity;
  final int vendorId;
  final String vendorName;

  CartItem({
    required this.menuItemId,
    required this.name,
    required this.price,
    required this.quantity,
    required this.vendorId,
    required this.vendorName,
  });

  Map<String, dynamic> toJson() {
    return {
      'menu_item_id': menuItemId,
      'name': name,
      'price': price,
      'quantity': quantity,
      'vendor_id': vendorId,
      'vendor_name': vendorName,
    };
  }

  factory CartItem.fromJson(Map<String, dynamic> json) {
    return CartItem(
      menuItemId: json['menu_item_id'],
      name: json['name'],
      price: json['price'],
      quantity: json['quantity'],
      vendorId: json['vendor_id'],
      vendorName: json['vendor_name'],
    );
  }
}

class Cart {
  final Map<int, CartItem> items = {}; // menuItemId -> CartItem
  int? vendorId;
  String? vendorName;

  // Explicit constructor
  Cart();

  // Named constructor for creating from JSON
  Cart.fromJson(Map<String, dynamic> json) {
    vendorId = json['vendor_id'];
    vendorName = json['vendor_name'];
    final itemsList = List<Map<String, dynamic>>.from(json['items'] ?? []);
    for (var itemJson in itemsList) {
      final item = CartItem.fromJson(itemJson);
      items[item.menuItemId] = item;
    }
  }

  void addItem(CartItem item) {
    if (vendorId == null) {
      vendorId = item.vendorId;
      vendorName = item.vendorName;
    } else if (vendorId != item.vendorId) {
      throw Exception('Cannot add items from different vendors');
    }

    if (items.containsKey(item.menuItemId)) {
      items[item.menuItemId]!.quantity += item.quantity;
    } else {
      items[item.menuItemId] = item;
    }
  }

  void removeItem(int menuItemId) {
    items.remove(menuItemId);
    if (items.isEmpty) {
      vendorId = null;
      vendorName = null;
    }
  }

  void updateQuantity(int menuItemId, int quantity) {
    if (items.containsKey(menuItemId)) {
      if (quantity <= 0) {
        removeItem(menuItemId);
      } else {
        items[menuItemId]!.quantity = quantity;
      }
    }
  }

  void clear() {
    items.clear();
    vendorId = null;
    vendorName = null;
  }

  int get totalItems {
    return items.values.fold(0, (sum, item) => sum + item.quantity);
  }

  int get subtotal {
    return items.values.fold(0, (sum, item) => sum + (item.price * item.quantity));
  }

  int get deliveryFee {
    return 50; // Fixed fee for now
  }

  int get serviceFee {
    return 20; // Fixed fee for now
  }

  int get total {
    return subtotal + deliveryFee + serviceFee;
  }

  bool get isEmpty => items.isEmpty;

  Map<String, dynamic> toJson() {
    return {
      'vendor_id': vendorId,
      'vendor_name': vendorName,
      'items': items.values.map((item) => item.toJson()).toList(),
      'subtotal': subtotal,
      'delivery_fee': deliveryFee,
      'service_fee': serviceFee,
      'total': total,
    };
  }
}