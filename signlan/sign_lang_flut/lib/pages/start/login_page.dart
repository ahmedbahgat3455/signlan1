import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';
import 'package:sign_lang_flut/firebase/auth/auth.dart';
import 'package:sign_lang_flut/pages/navbar/home_page.dart';
import 'package:sign_lang_flut/pages/reuseable/custombutton.dart';
import 'package:sign_lang_flut/pages/reuseable/textfield.dart';
import 'package:sign_lang_flut/pages/start/register_page.dart';

// Modify LoginPage to be stateful
class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  // ignore: library_private_types_in_public_api
  _LoginPageState createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final _auth = AuthService();
  final _email = TextEditingController();
  final _password = TextEditingController();

  @override
  void dispose() {
    super.dispose();
    _email.dispose();
    _password.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).colorScheme.background,
      resizeToAvoidBottomInset: false,
      body: Row(
        children: [
          SizedBox(width: MediaQuery.of(context).size.height * 0.02),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              SizedBox(height: MediaQuery.of(context).size.height * 0.03),
              Lottie.asset(
                'lib/assets/start_page.json',
                height: 130,
                width: 130,
              ),
              const Text("Welcome back,",
                  style: TextStyle(fontSize: 30, fontWeight: FontWeight.w900)),
              Text(
                "Get ready to complete your journey!",
                style: TextStyle(
                    color: Theme.of(context).colorScheme.secondary,
                    fontSize: 20,
                    fontWeight: FontWeight.w400),
              ),
              const SizedBox(height: 40),
              CustomTextField(
                hint: "Enter Email",
                label: "Email",
                controller: _email,
                icon: Icons.email_outlined,
              ),
              const SizedBox(height: 30),
              CustomTextField(
                hint: "Enter Password",
                label: "Password",
                controller: _password,
                icon: Icons.lock_outline_rounded,
                isPassword: true,
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.04),
              CustomButton(
                label: "Login",
                onPressed: _login,
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              Row(
                children: [
                  SizedBox(width: MediaQuery.of(context).size.height * 0.22),
                  Text(
                    'or',
                    style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        color: Colors.white),
                  ),
                ],
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              SizedBox(
                width: 360,
                height: 60,
                child: ElevatedButton(
                  style: ButtonStyle(
                    backgroundColor: MaterialStateProperty.all(Colors.white),
                    foregroundColor: MaterialStateProperty.all(Colors.black),
                    minimumSize:
                        MaterialStateProperty.all(const Size(280.0, 40.0)),
                  ),
                  onPressed: () {},
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Image.asset(
                        'lib/images/google_logo.png', // Replace with your image path (PNG/JPEG)
                        height: 20, // Adjust height as needed
                        width: 20, // Adjust width as needed
                      ),
                      const SizedBox(
                          width: 10), // Add spacing between logo and text
                      Text(
                        'LOGIN WITH GOOGLE',
                        style: const TextStyle(fontSize: 18),
                      ),
                    ],
                  ),
                ),
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.04),
              Row(children: [
                SizedBox(width: MediaQuery.of(context).size.height * 0.05),
                Text(
                  "Dont't have an account? ",
                  style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: Theme.of(context).colorScheme.secondary),
                ),
                InkWell(
                  onTap: () => goToSignup(context),
                  child: Text("Signup",
                      style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                          color: Theme.of(context).colorScheme.surface)),
                )
              ]),
              const Spacer()
            ],
          ),
        ],
      ),
    );
  }

  goToSignup(BuildContext context) => Navigator.push(
        context,
        MaterialPageRoute(builder: (context) => RegisterPage()),
      );

  goToHome(BuildContext context) => Navigator.push(
        context,
        MaterialPageRoute(
            builder: (context) => HomePage(
                  name: 'boudy',
                )),
      );
  _login() async {
    final user =
        await _auth.loginUserWithEmailAndPassword(_email.text, _password.text);

    if (user != null) {
      print("User Logged In");
      goToHome(context);
    }
  }
}
