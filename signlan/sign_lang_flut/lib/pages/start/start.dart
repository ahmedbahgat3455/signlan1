import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';
import 'package:sign_lang_flut/pages/navbar/nav_bar.dart';
import 'package:sign_lang_flut/pages/start/login_page.dart';
import 'package:sign_lang_flut/pages/start/register_page.dart';

class Start extends StatelessWidget {
  const Start({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).colorScheme.background,
      body: Column(
        mainAxisAlignment: MainAxisAlignment.start,
        children: [
          SizedBox(height: MediaQuery.of(context).size.height * 0.2),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Lottie.asset(
                'lib/assets/start_page.json',
                height: 250,
                width: 250,
              ),
            ],
          ),
          SizedBox(height: MediaQuery.of(context).size.height * 0.13),
          Text(
            "Communication made easy",
            style: TextStyle(
                color: Theme.of(context).colorScheme.secondary,
                fontSize: 28,
                fontWeight: FontWeight.w900),
          ),
          Text(
            textAlign: TextAlign.center,
            "Let's start your journey to easily \nlearn sign language",
            style: TextStyle(
                color: Theme.of(context).colorScheme.secondary,
                fontSize: 20,
                fontWeight: FontWeight.w400),
          ),
          SizedBox(height: MediaQuery.of(context).size.height * 0.05),
          Row(
            children: [
              SizedBox(width: MediaQuery.of(context).size.height * 0.02),
             ElevatedButton(
  style: ButtonStyle(
    shape: MaterialStateProperty.all<RoundedRectangleBorder>(
      RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(0.0), // Set corner radius to 0
        side: BorderSide(
          color: Colors.black, // Change this to your desired border color
          width: 0.7, // Adjust border width as needed
        ),
      ),
    ),
    backgroundColor: MaterialStateProperty.all(Theme.of(context).colorScheme.background), // Transparent background
    foregroundColor: MaterialStateProperty.all(Colors.white), // Text color
    minimumSize: MaterialStateProperty.all(const Size(170.0, 55.0)),
  ),
  onPressed: () {
    Navigator.push(
      context, // BuildContext of the current widget
      MaterialPageRoute(
        builder: (context) => const LoginPage(), // Route definition
      ),
    );
  },
  child: const Text('Login'),
),

              SizedBox(width: MediaQuery.of(context).size.height * 0.025),
              ElevatedButton(
                style: ButtonStyle(
                  shape: MaterialStateProperty.all<RoundedRectangleBorder>(
                    RoundedRectangleBorder(
                      borderRadius:
                          BorderRadius.circular(0.0), // Set corner radius to 0
                    ),
                  ),
                  backgroundColor: MaterialStateProperty.all(Colors.black),
                  foregroundColor: MaterialStateProperty.all(Colors.white),
                  minimumSize:
                      MaterialStateProperty.all(const Size(170.0, 55.0)),
                ),
                onPressed: () {
                  Navigator.push(
                    context, // BuildContext of the current widget
                    MaterialPageRoute(
                        builder: (context) =>
                            RegisterPage()), // Route definition
                  );
                },
                child: const Text('Register'),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
