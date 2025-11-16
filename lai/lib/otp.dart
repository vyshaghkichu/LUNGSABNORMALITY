import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:lai/login.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;

class OTPPage extends StatefulWidget {
  const OTPPage({Key? key}) : super(key: key);

  @override
  _OTPPageState createState() => _OTPPageState();
}

class _OTPPageState extends State<OTPPage> {
  final TextEditingController otpController = TextEditingController();
  bool isSubmitting = false;
  String? otpError;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Enter OTP"),
        backgroundColor: Colors.teal,
        centerTitle: true,
      ),
      body: SafeArea(
        child: Stack(
          children: [
            // Background Image (full screen)
            Positioned.fill(
              child: Image.asset(
                'asset/appbg2.jpg', // Replace with your image path
                fit: BoxFit.cover, // This makes the image cover the whole screen
              ),
            ),
            // Content on top of the image
            Padding(
              padding: const EdgeInsets.all(20.0),
              child: Column(
                children: [
                  const SizedBox(height: 20),
                  const Text(
                    "Enter OTP",
                    style: TextStyle(
                      fontSize: 30,
                      fontWeight: FontWeight.bold,
                      color: Colors.teal,
                    ),
                  ),
                  const SizedBox(height: 20),
                  TextField(
                    controller: otpController,
                    keyboardType: TextInputType.number,
                    decoration: InputDecoration(
                      hintText: 'Enter OTP',
                      filled: true, // This ensures the background color is applied
                      fillColor: Colors.white, // Set background color to white
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                        borderSide: const BorderSide(color: Colors.teal, width: 2),
                      ),
                      prefixIcon: const Icon(Icons.lock_outline, color: Colors.teal),
                    ),
                  ),
                  const SizedBox(height: 20),
                  if (otpError != null)
                    Text(
                      otpError!,
                      style: const TextStyle(color: Colors.red),
                    ),
                  const SizedBox(height: 20),
                  ElevatedButton.icon(
                    onPressed: isSubmitting
                        ? null
                        : () async {
                      if (otpController.text.trim().isEmpty) {
                        setState(() {
                          otpError = "OTP cannot be empty!";
                        });
                      } else {
                        setState(() {
                          isSubmitting = true;
                          otpError = null;
                        });
                        await _submitOTP();
                      }
                    },
                    icon: isSubmitting
                        ? const Icon(Icons.hourglass_empty)
                        : const Icon(Icons.send),
                    label: Text(isSubmitting ? 'Submitting...' : 'Submit OTP'),
                    style: ButtonStyle(
                      backgroundColor: MaterialStateProperty.all<Color>(const Color(0xFF6ADC50)),
                      padding: MaterialStateProperty.all<EdgeInsetsGeometry>(const EdgeInsets.symmetric(vertical: 15, horizontal: 20)),
                      shape: MaterialStateProperty.all<RoundedRectangleBorder>(RoundedRectangleBorder(borderRadius: BorderRadius.circular(30))),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _submitOTP() async {
    try {
      SharedPreferences sh = await SharedPreferences.getInstance();
      String urlBase = sh.getString('url').toString();
      String otp = sh.getString('otp').toString();
      String lid = sh.getString('lid').toString();

      if (otpController.text == otp) {
        var data = await http.post(
          Uri.parse(urlBase + "verify_otp"),
          body: {
            'lid': lid,
          },
        );
        var jsonData = json.decode(data.body);
        String status = jsonData['status'].toString();
        if (status == "valid") {
          SharedPreferences preferences = await SharedPreferences.getInstance();
          preferences.setString('lid', jsonData['lid'].toString());
          preferences.setString('otp', jsonData['otp'].toString());

          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Registration Completed Successfully')),
          );
          Navigator.push(
            context,
            MaterialPageRoute(builder: (context) => LoginPage()),
          );
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Registration Completed Successfully')),
          );
          Navigator.push(
            context,
            MaterialPageRoute(builder: (context) => LoginPage()),
          );
        }
      } else {
        setState(() {
          otpError = 'Invalid OTP';
        });
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Invalid OTP')),
        );
        Navigator.pop(context);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Registration Completed Successfully')),
        );
      }
    } catch (e) {
      setState(() {
        otpError = 'An error occurred, please try again later.';
      });
    } finally {
      setState(() {
        isSubmitting = false;
      });
    }
  }
}
