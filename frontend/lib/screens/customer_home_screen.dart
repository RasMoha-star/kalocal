import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/vendor_model.dart';
import 'vendor_menu_screen.dart';

// Temporary LocationData class for Windows development
class LocationData {
  final double? latitude;
  final double? longitude;
  
  LocationData({this.latitude, this.longitude});
  
  factory LocationData.fromMap(Map<String, dynamic> map) {
    return LocationData(
      latitude: map['latitude']?.toDouble(),
      longitude: map['longitude']?.toDouble(),
    );
  }
}

class CustomerHomeScreen extends StatefulWidget {
  const CustomerHomeScreen({super.key});

  @override
  State<CustomerHomeScreen> createState() => _CustomerHomeScreenState();
}

class _CustomerHomeScreenState extends State<CustomerHomeScreen> {
  List<VendorModel> _vendors = [];
  bool _isLoading = true;
  String? _error;
  LocationData? _currentLocation;

  @override
  void initState() {
    super.initState();
    _getLocationAndVendors();
  }

  Future<void> _getLocationAndVendors() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      const double defaultLat = -0.2833;
      const double defaultLng = 36.0667;
      
      _currentLocation = LocationData.fromMap({
        'latitude': defaultLat,
        'longitude': defaultLng,
      });
      
      final vendors = await ApiService.getNearbyVendors(
        defaultLat,
        defaultLng,
      );
      
      if (mounted) {
        setState(() {
          _vendors = vendors;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = 'Failed to load vendors';
          _isLoading = false;
        });
      }
    }
  }

  List<VendorModel> _getRecentVendors() {
    return _vendors.length > 3 ? _vendors.sublist(0, 3) : _vendors;
  }

  void _navigateToVendorMenu(VendorModel vendor) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => VendorMenuScreen(vendor: vendor),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('KaLocal'),
        backgroundColor: Colors.green,
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _getLocationAndVendors,
          ),
          IconButton(
            icon: const Icon(Icons.person),
            onPressed: () {
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('Profile coming soon!')),
              );
            },
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _getLocationAndVendors,
        child: _isLoading
            ? const Center(child: CircularProgressIndicator())
            : _error != null
                ? _buildErrorView()
                : CustomScrollView(
                    physics: const AlwaysScrollableScrollPhysics(),
                    slivers: [
                      SliverToBoxAdapter(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            _buildLocationHeader(),
                            _buildSearchBar(),
                            if (_getRecentVendors().isNotEmpty) ...[
                              _buildSectionHeader('Order Again'),
                              _buildRecentVendors(),
                            ],
                            _buildSectionHeader('Nearby You'),
                          ],
                        ),
                      ),
                      SliverList(
                        delegate: SliverChildBuilderDelegate(
                          (context, index) {
                            return _buildVendorCard(_vendors[index]);
                          },
                          childCount: _vendors.length,
                        ),
                      ),
                      const SliverToBoxAdapter(
                        child: SizedBox(height: 20),
                      ),
                    ],
                  ),
      ),
    );
  }

  Widget _buildLocationHeader() {
    return Container(
      padding: const EdgeInsets.all(16),
      color: Colors.green.shade50,
      child: Row(
        children: [
          const Icon(Icons.location_on, color: Colors.green, size: 20),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              _currentLocation != null
                  ? 'Delivering to: Menengai area'
                  : 'Setting location...',
              style: const TextStyle(fontSize: 14),
            ),
          ),
          TextButton(
            onPressed: _getLocationAndVendors,
            style: TextButton.styleFrom(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              minimumSize: Size.zero,
              tapTargetSize: MaterialTapTargetSize.shrinkWrap,
            ),
            child: const Text('Refresh'),
          ),
        ],
      ),
    );
  }

  Widget _buildSearchBar() {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
      child: TextField(
        decoration: InputDecoration(
          hintText: 'Search for food or restaurant...',
          prefixIcon: const Icon(Icons.search, size: 20),
          contentPadding: const EdgeInsets.symmetric(vertical: 12),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(8),
            borderSide: BorderSide.none,
          ),
          filled: true,
          fillColor: Colors.grey.shade100,
          isDense: true,
        ),
        onTap: () {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Search coming soon!')),
          );
        },
      ),
    );
  }

  Widget _buildSectionHeader(String title) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            title,
            style: const TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
          TextButton(
            onPressed: () {
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text('All $title coming soon!')),
              );
            },
            style: TextButton.styleFrom(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              minimumSize: Size.zero,
              tapTargetSize: MaterialTapTargetSize.shrinkWrap,
            ),
            child: const Text('See All'),
          ),
        ],
      ),
    );
  }

  Widget _buildRecentVendors() {
    final recent = _getRecentVendors();
    return SizedBox(
      height: 130, // Reduced from 140
      child: ListView.builder(
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.symmetric(horizontal: 16),
        itemCount: recent.length,
        itemBuilder: (context, index) {
          final vendor = recent[index];
          return Container(
            width: 110, // Reduced from 120
            margin: const EdgeInsets.only(right: 8), // Reduced from 12
            child: _buildRecentVendorCard(vendor),
          );
        },
      ),
    );
  }

  Widget _buildRecentVendorCard(VendorModel vendor) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(8),
      ),
      child: InkWell(
        onTap: () => _navigateToVendorMenu(vendor),
        borderRadius: BorderRadius.circular(8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              flex: 2,
              child: Container(
                decoration: BoxDecoration(
                  color: Colors.grey.shade300,
                  borderRadius: const BorderRadius.vertical(
                    top: Radius.circular(8),
                  ),
                ),
                child: vendor.imageUrl != null
                    ? Image.network(
                        vendor.imageUrl!,
                        fit: BoxFit.cover,
                        width: double.infinity,
                        errorBuilder: (context, error, stackTrace) {
                          return const Center(
                            child: Icon(Icons.restaurant, size: 24),
                          );
                        },
                      )
                    : const Center(
                        child: Icon(Icons.restaurant, size: 24),
                      ),
              ),
            ),
            Expanded(
              child: Padding(
                padding: const EdgeInsets.all(4), // Reduced from 6
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      vendor.businessName,
                      style: const TextStyle(
                        fontWeight: FontWeight.bold,
                        fontSize: 11, // Reduced from 12
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 1), // Reduced from 2
                    Row(
                      children: [
                        Icon(
                          vendor.isOpen ? Icons.circle : Icons.circle_outlined,
                          size: 6, // Reduced from 8
                          color: vendor.isOpen ? Colors.green : Colors.red,
                        ),
                        const SizedBox(width: 2), // Reduced from 4
                        Text(
                          vendor.isOpen ? 'Open' : 'Closed',
                          style: TextStyle(
                            fontSize: 9, // Reduced from 10
                            color: vendor.isOpen ? Colors.green : Colors.red,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildVendorCard(VendorModel vendor) {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(8),
      ),
      child: InkWell(
        onTap: () => _navigateToVendorMenu(vendor),
        borderRadius: BorderRadius.circular(8),
        child: Padding(
          padding: const EdgeInsets.all(10), // Reduced from 12
          child: Row(
            children: [
              Container(
                width: 50, // Reduced from 60
                height: 50, // Reduced from 60
                decoration: BoxDecoration(
                  color: Colors.grey.shade300,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: vendor.imageUrl != null
                    ? Image.network(
                        vendor.imageUrl!,
                        fit: BoxFit.cover,
                        errorBuilder: (context, error, stackTrace) {
                          return const Icon(Icons.restaurant, size: 24);
                        },
                      )
                    : const Icon(Icons.restaurant, size: 24),
              ),
              const SizedBox(width: 10), // Reduced from 12
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      vendor.businessName,
                      style: const TextStyle(
                        fontWeight: FontWeight.bold,
                        fontSize: 15, // Reduced from 16
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 2), // Reduced from 4
                    Wrap(
                      spacing: 6, // Reduced from 8
                      runSpacing: 2, // Reduced from 4
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 4, // Reduced from 6
                            vertical: 1, // Reduced from 2
                          ),
                          decoration: BoxDecoration(
                            color: vendor.isOpen 
                                ? Colors.green.shade50 
                                : Colors.red.shade50,
                            borderRadius: BorderRadius.circular(4),
                          ),
                          child: Text(
                            vendor.isOpen ? 'Open' : 'Closed',
                            style: TextStyle(
                              fontSize: 11, // Reduced from 12
                              color: vendor.isOpen 
                                  ? Colors.green.shade700 
                                  : Colors.red.shade700,
                            ),
                          ),
                        ),
                        if (vendor.distance != null)
                          Text(
                            '${vendor.distance!.toStringAsFixed(1)} km',
                            style: TextStyle(
                              fontSize: 11, // Reduced from 12
                              color: Colors.grey.shade600,
                            ),
                          ),
                      ],
                    ),
                  ],
                ),
              ),
              Icon(
                Icons.chevron_right,
                size: 20, // Reduced from default
                color: Colors.grey.shade400,
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildErrorView() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.error_outline,
              size: 64,
              color: Colors.red.shade300,
            ),
            const SizedBox(height: 16),
            Text(
              _error ?? 'Something went wrong',
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 16),
            ),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: _getLocationAndVendors,
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.green,
                foregroundColor: Colors.white,
              ),
              child: const Text('Try Again'),
            ),
          ],
        ),
      ),
    );
  }
}