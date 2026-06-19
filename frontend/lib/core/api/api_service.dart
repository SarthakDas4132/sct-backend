import 'dart:convert';
import 'package:http/http.dart' as http;
import '../constants/api_constants.dart';

/// Base HTTP client for all API calls.
/// All services use this class — do not call http directly in services.
class ApiService {
  final http.Client _client = http.Client();

  Map<String, String> get _headers => {'Content-Type': 'application/json'};

  Future<dynamic> get(String endpoint) async {
    final res = await _client.get(
      Uri.parse('${ApiConstants.baseUrl}$endpoint'),
      headers: _headers,
    );
    return _handleResponse(res);
  }

  Future<dynamic> post(String endpoint, Map<String, dynamic> body) async {
    final res = await _client.post(
      Uri.parse('${ApiConstants.baseUrl}$endpoint'),
      headers: _headers,
      body: jsonEncode(body),
    );
    return _handleResponse(res);
  }

  Future<dynamic> put(String endpoint, Map<String, dynamic> body) async {
    final res = await _client.put(
      Uri.parse('${ApiConstants.baseUrl}$endpoint'),
      headers: _headers,
      body: jsonEncode(body),
    );
    return _handleResponse(res);
  }

  Future<dynamic> delete(String endpoint) async {
    final res = await _client.delete(
      Uri.parse('${ApiConstants.baseUrl}$endpoint'),
      headers: _headers,
    );
    return _handleResponse(res);
  }

  /// Downloads PDF bytes — used for invoice download
  Future<List<int>> getBytes(String endpoint) async {
    final res = await _client.get(
      Uri.parse('${ApiConstants.baseUrl}$endpoint'),
    );
    if (res.statusCode == 200) return res.bodyBytes;
    throw Exception('Failed to download file');
  }

  dynamic _handleResponse(http.Response res) {
    final body = jsonDecode(res.body);
    if (res.statusCode >= 200 && res.statusCode < 300) return body;
    throw Exception(body['detail'] ?? 'Request failed: ${res.statusCode}');
  }
}
