import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';

class ViewDoubtsPage extends StatefulWidget {
  @override
  _ViewDoubtsPageState createState() => _ViewDoubtsPageState();
}

class _ViewDoubtsPageState extends State<ViewDoubtsPage> {
  List<dynamic> _doubts = [];
  final TextEditingController _doubtController = TextEditingController();

  @override
  void initState() {
    super.initState();
    _fetchDoubts();
  }

  // Fetch doubts from the server
  Future<void> _fetchDoubts() async {
    SharedPreferences sh = await SharedPreferences.getInstance();
    String? urlBase = sh.getString('url'); // Assuming server URL is stored here
    if (urlBase == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Server URL not configured')),
      );
      return;
    }

    var uri = Uri.parse(urlBase + 'view_doubts'); // Modify the endpoint as per your API
    var response = await http.get(uri);
    var jsonResponse = json.decode(response.body);

    if (jsonResponse['status'] == 'success') {
      setState(() {
        _doubts = jsonResponse['doubts'];
      });
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Failed to fetch doubts')),
      );
    }
  }

  // Delete doubt
  Future<void> _deleteDoubt(dynamic doubtId) async {
    try {
      SharedPreferences sh = await SharedPreferences.getInstance();
      String? urlBase = sh.getString('url'); // Assuming server URL is stored here
      if (urlBase == null) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Server URL not configured')),
        );
        return;
      }

      var uri = Uri.parse(urlBase + 'delete_doubt'); // Modify the endpoint to match your API
      var response = await http.post(uri, body: {
        'doubt_id': doubtId.toString(), // Convert doubtId to String here
      });

      var jsonResponse = json.decode(response.body);

      if (jsonResponse['status'] == 'success') {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Doubt deleted successfully')),
        );
        _fetchDoubts(); // Refresh the list of doubts after deletion
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Failed to delete doubt')),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    }
  }

  Future<void> _submitDoubt() async {
    try {
      String doubtText = _doubtController.text.trim();

      // Check if the doubt is empty or only spaces
      if (doubtText.isEmpty) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please Enter the Doubt')),
        );
        return;
      }

      // Ensure the doubt contains only letters and spaces
      RegExp regExp = RegExp(r'^[a-zA-Z\s]*$');
      if (!regExp.hasMatch(doubtText)) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please Enter a valid doubt')),
        );
        return;
      }

      SharedPreferences sh = await SharedPreferences.getInstance();
      String? urlBase = sh.getString('url'); // Assuming server URL is stored here
      if (urlBase == null) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Server URL not configured')),
        );
        return;
      }

      String? userId = sh.getString('lid'); // Ensure user ID is stored after login
      if (userId == null) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('User not logged in')),
        );
        return;
      }

      var uri = Uri.parse(urlBase + 'submit_doubt'); // Modify the endpoint to match your API
      var request = http.MultipartRequest('POST', uri)
        ..fields['user_id'] = userId
        ..fields['doubt'] = doubtText;

      var response = await request.send();
      var responseData = await response.stream.bytesToString();
      var jsonResponse = json.decode(responseData);

      if (jsonResponse['status'] == 'success') {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Doubt submitted successfully')),
        );
        _doubtController.clear(); // Clear the doubt text field
        _fetchDoubts(); // Refresh the list of doubts after submission
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Failed to submit doubt')),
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
        title: const Text('View and Submit Doubts'),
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
            // Doubt input form
            Flexible(
              flex: 1,
              child: TextField(
                controller: _doubtController,
                maxLines: null,  // Allow dynamic line growth
                decoration: const InputDecoration(
                  labelText: 'Your Doubt',
                  filled: true, // Background color enabled
                  fillColor: Colors.white, // White background color
                  border: OutlineInputBorder(),
                  alignLabelWithHint: true,
                ),
              ),
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _submitDoubt,
              child: const Text('Submit'),
              style: ElevatedButton.styleFrom(
                primary: Colors.teal, // Set background color here
                onPrimary: Colors.white, // Set text color here
                padding: EdgeInsets.symmetric(vertical: 12, horizontal: 24), // Optional padding
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(30), // Optional rounded corners
                ),
              ),

            ),
            const SizedBox(height: 16),
            // Display doubts
            _doubts.isEmpty
                ? const Center(child: Text('NO DOUBT SUBMITTED', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)))
                : Expanded(
              child: ListView.builder(
                itemCount: _doubts.length,
                itemBuilder: (context, index) {
                  var doubt = _doubts[index];
                  return Card(
                    margin: const EdgeInsets.symmetric(vertical: 8.0),
                    child: ListTile(
                      title: Text(doubt['doubt']),
                      subtitle: Text(doubt['reply']),
                      trailing: IconButton(
                        icon: const Icon(Icons.delete),
                        onPressed: () {
                          // Call the delete function
                          _deleteDoubt(doubt['id']);
                        },
                      ),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _doubtController.dispose();
    super.dispose();
  }
}
