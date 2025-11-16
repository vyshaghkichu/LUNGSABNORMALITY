import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: FeedbackPage(),
    );
  }
}

class FeedbackPage extends StatefulWidget {
  @override
  _FeedbackPageState createState() => _FeedbackPageState();
}

class _FeedbackPageState extends State<FeedbackPage> {
  final TextEditingController _feedbackController = TextEditingController();
  List<Map<String, dynamic>> _feedbackList = [];

  @override
  void initState() {
    super.initState();
    _fetchSubmittedFeedbacks();
  }

  Future<void> _submitFeedback() async {
    try {
      // Get the server URL from SharedPreferences
      SharedPreferences sh = await SharedPreferences.getInstance();
      String? urlBase = sh.getString('url');
      if (urlBase == null) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Server URL not configured')),
        );
        return;
      }

      // Check if the feedback contains at least one letter
      if (_feedbackController.text.trim().isEmpty || !_feedbackController.text.contains(RegExp(r'^[a-zA-Z\s]*$'))) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please Enter a valid Feedback')),
        );
        return;
      }

      // Prepare the URI for feedback submission
      var uri = Uri.parse(urlBase + 'submit_feedback');
      var request = http.MultipartRequest('POST', uri)
        ..fields['user_id'] = '1'  // Replace with the actual user ID
        ..fields['feedback'] = _feedbackController.text.trim();

      // Send the request
      var response = await request.send();
      var responseData = await response.stream.bytesToString();
      var jsonResponse = json.decode(responseData);

      // Handle the response
      if (jsonResponse['status'] == 'success') {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Feedback submitted successfully')),
          );
          // Clear the feedback text field
          _feedbackController.clear();
          Navigator.pop(context); // Close the feedback page
        }
      } else {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Please Enter the Feedback')),
          );
        }
      }
    } catch (e) {
      // Handle errors
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e')),
        );
      }
    }
  }

  Future<void> _fetchSubmittedFeedbacks() async {
    try {
      SharedPreferences sh = await SharedPreferences.getInstance();
      String? urlBase = sh.getString('url');
      if (urlBase == null) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Server URL not configured')),
        );
        return;
      }

      var uri = Uri.parse(urlBase + 'get_feedbacks');
      var response = await http.get(uri);
      if (response.statusCode == 200) {
        var jsonResponse = json.decode(response.body);
        setState(() {
          _feedbackList = List<Map<String, dynamic>>.from(jsonResponse['feedbacks']);
        });
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Failed to load feedbacks')),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Submit Feedback'),
        centerTitle: true,
        backgroundColor: Colors.teal,
      ),
      body: Container(
        decoration: BoxDecoration(
          image: DecorationImage(
            image: AssetImage('asset/appbg2.jpg'), // Set your image path here
            fit: BoxFit.cover,
          ),
        ),
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Expanded(
              child: ListView.builder(
                itemCount: _feedbackList.length,
                itemBuilder: (context, index) {
                  final feedback = _feedbackList[index];
                  return Card(
                    margin: const EdgeInsets.symmetric(vertical: 8.0),
                    child: ListTile(
                      title: Text(feedback['feedback']),
                      subtitle: Text(feedback['reply']),
                    ),
                  );
                },
              ),
            ),
            TextField(
              controller: _feedbackController,
              maxLines: 5,
              decoration: const InputDecoration(
                labelText: 'Enter your feedback here...',
                border: OutlineInputBorder(),
                filled: true,
                fillColor: Colors.white,
              ),
            ),
            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: _submitFeedback,
              child: const Text('Submit '),
              style: ElevatedButton.styleFrom(
                primary: Colors.teal, // Set background color here
                onPrimary: Colors.white, // Set text color here
                padding: EdgeInsets.symmetric(vertical: 12, horizontal: 24), // Optional padding
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(30), // Optional rounded corners
                ),
              ),

            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _feedbackController.dispose();
    super.dispose();
  }
}
