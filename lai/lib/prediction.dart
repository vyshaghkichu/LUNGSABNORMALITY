import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class PredictionPage extends StatefulWidget {
  final File imageFile; // Receive image from another page

  PredictionPage({required this.imageFile});

  @override
  _PredictionPageState createState() => _PredictionPageState();
}

class _PredictionPageState extends State<PredictionPage> {
  String? _predictionResult;
  String? _treatmentTips;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _uploadImage(widget.imageFile); // Automatically upload when page opens
  }

  Future<void> _uploadImage(File image) async {
    setState(() {
      _isLoading = true;
    });

    final prefs = await SharedPreferences.getInstance();
    String ip = prefs.getString("url") ?? ""; // Get backend URL from shared preferences
    String url = "$ip/upload_image"; // Backend API endpoint

    try {
      var request = http.MultipartRequest('POST', Uri.parse(url));
      request.files.add(await http.MultipartFile.fromPath('image', image.path));
      var response = await request.send();

      if (response.statusCode == 200) {
        var responseData = await http.Response.fromStream(response);
        var jsonResponse = json.decode(responseData.body);

        setState(() {
          _predictionResult = jsonResponse['message'] ?? 'Invalid Image.';
          _treatmentTips = jsonResponse['treatment_tips'] ?? 'No treatment tips available.';
        });
      } else {
        setState(() {
          _predictionResult = 'Prediction failed. Try again.';
          _treatmentTips = null;
        });
      }
    } catch (e) {
      setState(() {
        _predictionResult = 'An error occurred: $e';
        _treatmentTips = null;
      });
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("X-Ray Prediction Result"),
        backgroundColor: Colors.teal,
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Container(
              height: 200,
              width: double.infinity,
              decoration: BoxDecoration(
                border: Border.all(color: Colors.teal),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Image.file(widget.imageFile, fit: BoxFit.cover),
            ),
            const SizedBox(height: 20),
            if (_isLoading)
              const CircularProgressIndicator()
            else if (_predictionResult != null)
              Column(
                children: [
                  Card(
                    color: Colors.teal.shade50,
                    margin: const EdgeInsets.all(8),
                    child: ListTile(
                      leading: const Icon(Icons.analytics, color: Colors.teal),
                      title: const Text("Prediction Result"),
                      subtitle: Text(_predictionResult!),
                    ),
                  ),
                  if (_treatmentTips != null)
                    Card(
                      color: Colors.lightBlue.shade50,
                      margin: const EdgeInsets.all(8),
                      child: ListTile(
                        leading: const Icon(Icons.healing, color: Colors.blue),
                        title: const Text("Treatment Tips"),
                        subtitle: Text(_treatmentTips!),
                      ),
                    ),
                ],
              ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: () => Navigator.pop(context),
              child: const Text("Back"),
              style: ElevatedButton.styleFrom(
                primary: Colors.teal,
                onPrimary: Colors.white,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
