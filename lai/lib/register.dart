import 'dart:convert';
import 'package:flutter/services.dart';
import 'package:flutter/material.dart';
import 'package:lai/otp.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;
import 'otp.dart'; // Make sure to import OTPPage

class Registration extends StatefulWidget {
  const Registration({Key? key}) : super(key: key);

  @override
  _RegistrationState createState() => _RegistrationState();
}

class _RegistrationState extends State<Registration> {
  final TextEditingController fnameController = TextEditingController();
  final TextEditingController jobController = TextEditingController();
  final TextEditingController genderController = TextEditingController();
  final TextEditingController phoneController = TextEditingController();
  final TextEditingController emailController = TextEditingController();
  final TextEditingController usernameController = TextEditingController();
  final TextEditingController passwordController = TextEditingController();
  String? selectedGender;
  final _formKey = GlobalKey<FormState>();
  bool isSubmitting = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      appBar: AppBar(
        title: const Text("LAI App"),
        backgroundColor: Colors.teal,
        centerTitle: true,
      ),
      body: SafeArea(
        child: Container(
          decoration: BoxDecoration(
            image: DecorationImage(
              image: AssetImage('asset/appbg2.jpg'), // Set your image path here
              fit: BoxFit.cover,
            ),
          ),
          child: Form(
            key: _formKey,
            child: SingleChildScrollView(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 20.0),
                child: Column(
                  children: [
                    const SizedBox(height: 20),
                    const Text(
                      "Register",
                      style: TextStyle(
                        fontSize: 30,
                        fontWeight: FontWeight.bold,
                        color: Colors.teal,
                      ),
                    ),
                    const SizedBox(height: 20),
                    _buildTextField(
                      controller: fnameController,
                      hintText: "First Name",
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Please enter a valid first name';
                        }
                        if (!RegExp(r'^[a-zA-Z\s]+$').hasMatch(value)) {
                          return 'First name cannot contain numbers or special characters';
                        }
                        return null;
                      },
                      icon: Icons.person_outline,
                    ),
                    _buildTextField(
                      controller: jobController,
                      hintText: "Job",
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Please enter a valid job';
                        }
                        if (!RegExp(r'^[a-zA-Z\s]+$').hasMatch(value)) {
                          return 'Job cannot contain numbers or special characters';
                        }
                        return null;
                      },
                      icon: Icons.work_outline,
                    ),
                    Padding(
                      padding: const EdgeInsets.all(8.0),
                      child: DropdownButtonFormField<String>(
                        decoration: InputDecoration(
                          fillColor: Colors.white,
                          filled: true,
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: const BorderSide(color: Colors.teal, width: 2),
                          ),
                          hintText: "Gender",
                          prefixIcon: const Icon(Icons.transgender, color: Colors.teal),
                        ),
                        value: selectedGender,
                        items: const [
                          DropdownMenuItem(value: "Male", child: Text("Male")),
                          DropdownMenuItem(value: "Female", child: Text("Female")),
                          DropdownMenuItem(value: "Prefer not to say", child: Text("Prefer not to say")),
                        ],
                        onChanged: (value) {
                          setState(() {
                            selectedGender = value;
                          });
                        },
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Please select your gender';
                          }
                          return null;
                        },
                      ),
                    ),
                    _buildTextField(
                      controller: phoneController,
                      hintText: "Phone",
                      inputFormatters: [
                        LengthLimitingTextInputFormatter(10),
                        FilteringTextInputFormatter.digitsOnly,
                      ],
                      validator: (value) {
                        if (value!.isEmpty) {
                          return 'Please enter your phone number';
                        } else if (!RegExp(r'^[1-9][0-9]{9}$').hasMatch(value)) {
                          return 'Enter a valid 10-digit phone number';
                        }
                        return null;
                      },
                      icon: Icons.phone_android,
                    ),
                    _buildTextField(
                      controller: emailController,
                      hintText: "Email",
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'Please enter your email';
                        }
                        String pattern = r'^[a-zA-Z0-9]+@gmail\.com$';
                        if (!RegExp(pattern).hasMatch(value)) {
                          return 'Enter a valid Gmail address';
                        }
                        return null;
                      },
                      icon: Icons.email_outlined,
                    ),
                    _buildTextField(
                      controller: usernameController,
                      hintText: "Username",
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Please enter a valid username';
                        }
                        return null;
                      },
                      icon: Icons.person_outline,
                    ),
                    _buildTextField(
                      controller: passwordController,
                      hintText: "Password",
                      obscureText: true,
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Please enter a valid password';
                        } else if (!RegExp(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{6,}$')
                            .hasMatch(value)) {
                          return 'Password must contain uppercase, lowercase, number, and special character';
                        }
                        return null;
                      },
                      icon: Icons.lock_outline,
                    ),
                    const SizedBox(height: 20),
                    ElevatedButton.icon(
                      onPressed: isSubmitting
                          ? null
                          : () async {
                        if (!_formKey.currentState!.validate()) {
                          print("Validation failed");
                        } else {
                          setState(() {
                            isSubmitting = true;
                          });
                          final sh = await SharedPreferences.getInstance();
                          String fname = fnameController.text.toString();
                          String job = jobController.text.toString();
                          String gender = selectedGender ?? '';
                          String phone = phoneController.text.toString();
                          String email = emailController.text.toString();
                          String uname = usernameController.text.toString();
                          String password = passwordController.text.toString();

                          String url = sh.getString("url").toString();
                          var data = await http.post(
                            Uri.parse(url + "registrationcode"),
                            body: {
                              'fname': fname,
                              'job': job,
                              'gender': gender,
                              'phone': phone,
                              'email': email,
                              'uname': uname,
                              'password': password,
                              'lid': sh.getString("lid").toString(),
                            },
                          );
                          var jsonData = json.decode(data.body);
                          String status = jsonData['task'].toString();
                          if (status == "valid") {
                            // Set registration status as "pending" (this should ideally be handled by the backend)
                            SharedPreferences preferences = await SharedPreferences.getInstance();
                            preferences.setString('lid',  jsonData['lid'].toString());
                            preferences.setString('otp',  jsonData['otp'].toString());

                            // Navigate to OTP Page
                            Navigator.push(
                              context,
                              MaterialPageRoute(builder: (context) => OTPPage()), // Navigate to OTP page
                            );
                          } else {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(content: Text(jsonData['error'] ?? 'Username Exists')),
                            );
                          }
                          setState(() {
                            isSubmitting = false;
                          });
                        }
                      },
                      icon: isSubmitting ? const Icon(Icons.hourglass_empty) : const Icon(Icons.send),
                      label: Text(isSubmitting ? 'Submitting...' : 'Submit'),
                      style: ButtonStyle(
                        backgroundColor: MaterialStateProperty.all<Color>(  Colors.teal),
                        padding: MaterialStateProperty.all<EdgeInsetsGeometry>(const EdgeInsets.symmetric(vertical: 15, horizontal: 20)),
                        shape: MaterialStateProperty.all<RoundedRectangleBorder>(RoundedRectangleBorder(borderRadius: BorderRadius.circular(30))),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildTextField({
    required TextEditingController controller,
    required String hintText,
    required String? Function(String?) validator,
    IconData? icon,
    bool obscureText = false,
    List<TextInputFormatter>? inputFormatters,
  }) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8.0),
      child: TextFormField(
        controller: controller,
        obscureText: obscureText,
        inputFormatters: inputFormatters,
        decoration: InputDecoration(
          filled: true,
          fillColor: Colors.white,
          hintText: hintText,
          prefixIcon: icon != null ? Icon(icon, color: Colors.teal) : null,
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(12),
            borderSide: const BorderSide(color: Colors.teal, width: 2),
          ),
        ),
        validator: validator,
      ),
    );
  }
}
