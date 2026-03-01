class VendorModel {
  final int id;
  final String businessName;
  final double latitude;
  final double longitude;
  final bool isOpen;
  final double? distance;
  final String? imageUrl;

  VendorModel({
    required this.id,
    required this.businessName,
    required this.latitude,
    required this.longitude,
    required this.isOpen,
    this.distance,
    this.imageUrl,
  });

  factory VendorModel.fromJson(Map<String, dynamic> json) {
    return VendorModel(
      id: json['id'] ?? 0,
      businessName: json['business_name'] ?? 'Unknown',
      latitude: (json['latitude'] ?? 0).toDouble(),
      longitude: (json['longitude'] ?? 0).toDouble(),
      isOpen: json['is_open'] ?? false,
      distance: json['distance']?.toDouble(),
      imageUrl: json['image_url'],
    );
  }
}