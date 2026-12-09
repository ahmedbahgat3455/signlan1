import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';
import 'package:sign_lang_flut/firebase/auth/auth.dart';
import 'package:sign_lang_flut/firebase/firestore/achievements_DB.dart';
import 'package:sign_lang_flut/firebase/firestore/levels.dart';
import 'package:sign_lang_flut/pages/navbar/home_page.dart';
import 'package:sign_lang_flut/pages/reuseable/custombutton.dart';
import 'package:sign_lang_flut/pages/reuseable/textfield.dart';
import 'package:sign_lang_flut/pages/start/login_page.dart';
import 'package:cloud_firestore/cloud_firestore.dart';

class RegisterPage extends StatelessWidget {
  final _auth = AuthService();
  final FirebaseFirestore firestore = FirebaseFirestore.instance;

  final _name = TextEditingController();
  final _email = TextEditingController();
  final _password = TextEditingController();
  final _phoneno = TextEditingController();

  // ... Implement your registration form here
  String username = "";
  String password = "";

  RegisterPage({super.key});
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
              SizedBox(height: MediaQuery.of(context).size.height * 0.04),
              Lottie.asset(
                'lib/assets/start_page.json',
                height: 130,
                width: 130,
              ),
              const Text("Get On Board!",
                  style: TextStyle(fontSize: 30, fontWeight: FontWeight.w900)),
              Text(
                "Create your account to start your journey!",
                style: TextStyle(
                    color: Theme.of(context).colorScheme.secondary,
                    fontSize: 18,
                    fontWeight: FontWeight.w400),
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              CustomTextField(
                hint: "Enter Username",
                label: "Username",
                controller: _name,
                icon: Icons.person,
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              CustomTextField(
                hint: "Enter Phone no",
                label: "Phone no",
                controller: _phoneno,
                icon: Icons.phone,
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              CustomTextField(
                hint: "Enter Email",
                label: "Email",
                controller: _email,
                icon: Icons.email_outlined,
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              CustomTextField(
                hint: "Enter Password",
                label: "Password",
                controller: _password,
                icon: Icons.lock_outline_rounded,
                isPassword: true, // Specify that this field is a password field
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.02),
              CustomButton(
                label: "SIGNUP",
                onPressed: () async {
                  await _signup(context);
                },
              ),
              const SizedBox(height: 5),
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
                        'SIGN-UP WITH GOOGLE',
                        style: const TextStyle(fontSize: 18),
                      ),
                    ],
                  ),
                ),
              ),
              SizedBox(height: MediaQuery.of(context).size.height * 0.03),
              Row(children: [
                SizedBox(width: MediaQuery.of(context).size.height * 0.05),
                Text(
                  "Already have an account? ",
                  style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: Theme.of(context).colorScheme.secondary),
                ),
                InkWell(
                  onTap: () => goToLogin(context),
                  child: Text("Sign-in",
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

  _signup(BuildContext context) async {
    try {
      final user = await _auth.createUserWithEmailAndPassword(
          _email.text, _password.text);
      if (user != null) {
        print("User Created Succesfully");

        // Create a document in the users collection with the user's name
        await firestore.collection('users').doc(user.uid).set({
          'name': _name.text,
          'email': _email.text,
          'score': 0,
          'progress': 0.0,
          'level': 0
        });

        // Call the AchievementsService to create initial achievements
        final achievementsService = AchievementsService();
        await achievementsService.createInitialAchievements(user.uid);
        final levelsColletion = LevelsService();
        await levelsColletion.createInitialLevel(user.uid);

        goToHome(context, _name.text);
      }
    } catch (error) {
      // Handle errors appropriately, e.g., display an error message to the user
      print("Error creating user: $error");
    }
  }

  goToLogin(BuildContext context) => Navigator.push(
        context,
        MaterialPageRoute(builder: (context) => const LoginPage()),
      );

  goToHome(BuildContext context, String name) => Navigator.push(
        context,
        MaterialPageRoute(
            builder: (context) => HomePage(
                  name: name,
                )),
      );
}
