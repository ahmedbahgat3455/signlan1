import 'package:flutter/material.dart';
import 'package:sign_lang_flut/pages/navbar/achivements.dart';
import 'package:sign_lang_flut/pages/navbar/cam_provider.dart';
import 'package:sign_lang_flut/pages/navbar/drawer.dart';
import 'package:sign_lang_flut/pages/navbar/intro_quiz.dart';
import 'package:sign_lang_flut/pages/navbar/profile.dart';
import 'package:sign_lang_flut/pages/navbar/search.dart';
import 'package:sign_lang_flut/pages/reuseable/button.dart';
import 'package:firebase_auth/firebase_auth.dart';

class HomePage extends StatefulWidget {
  final String name;
  HomePage({super.key, required this.name});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  final user = FirebaseAuth.instance.currentUser;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: const MainDrawer(),
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.background,
        leading: Builder(
          builder: (BuildContext context) {
            return IconButton(
              icon: const Icon(Icons.menu),
              style: ButtonStyle(
                iconSize: MaterialStateProperty.all(30),
                iconColor: MaterialStateProperty.all(
                    Theme.of(context).colorScheme.secondary),
              ),
              onPressed: () {
                Scaffold.of(context).openDrawer();
              },
              tooltip: MaterialLocalizations.of(context).openAppDrawerTooltip,
            );
          },
        ),
        actions: [
          IconButton(
            icon: const Icon(
              Icons.person_rounded,
            ),
            style: ButtonStyle(
              iconSize: MaterialStateProperty.all(30),
              iconColor: MaterialStateProperty.all(
                  Theme.of(context).colorScheme.secondary),
            ),
            onPressed: () {
              Navigator.pushReplacement(
                context,
                MaterialPageRoute(
                    builder: (context) => profile(
                          val: 0.557,
                        )),
              );
            },
          ),
        ],
      ),
      backgroundColor: Theme.of(context).colorScheme.background,
      body: Stack(
        children: [
          Positioned(
            top: 0,
            child: Row(
              children: [
                const SizedBox(
                  width: 120,
                ),
                Image.asset(
                  'lib/images/welcome-back.png',
                  width: 140,
                  height: 140,
                )
              ],
            ),
          ),
          Positioned(
            bottom: 0,
            child: Container(
              width: 395,
              height: 480,
              decoration: const BoxDecoration(
                color: Color.fromARGB(255, 238, 238, 238),
                borderRadius: BorderRadius.only(
                  topLeft: Radius.circular(60.0), // Adjust radius as needed
                  topRight: Radius.circular(60.0),
                ),
              ),
              child: Column(
                children: [
                  const SizedBox(
                    height: 30,
                  ),
                  Row(
                    children: [
                      const SizedBox(
                        width: 20,
                      ),
                      InkWell(
                        onTap: () {
                          Navigator.pushReplacement(
                            context,
                            MaterialPageRoute(
                                builder: (context) => Achivements()),
                          );
                        },
                        child: Button(
                          colors: [
                            const Color.fromARGB(255, 248, 169, 142),
                            const Color.fromARGB(255, 187, 137, 44)
                          ],
                          img: 'lib/images/gold-medal.png',
                          name: 'Badges',
                        ),
                      ),
                      const SizedBox(
                        width: 30,
                      ),
                      InkWell(
                        onTap: () {
                          Navigator.pushReplacement(
                            context,
                            MaterialPageRoute(
                                builder: (context) => const cam_provider()),
                          );
                        },
                        child: Button(
                          colors: [
                            Colors.lightBlue,
                            const Color.fromARGB(255, 0, 38, 68)
                          ],
                          img: 'lib/images/camera (2).png',
                          name: 'Camera',
                        ),
                      )
                    ],
                  ),
                  const SizedBox(
                    height: 30,
                  ),
                  Row(
                    children: [
                      const SizedBox(
                        width: 20,
                      ),
                      InkWell(
                        onTap: () {
                          Navigator.pushReplacement(
                            context,
                            MaterialPageRoute(
                                builder: (context) => const Search_Page()),
                          );
                          // Your button press action here (e.g., print("Button pressed!"))
                        },
                        child: Button(
                          colors: [Colors.deepPurpleAccent, Colors.purple],
                          img: 'lib/images/search.png',
                          name: 'Search',
                        ),
                      ),
                      const SizedBox(
                        width: 30,
                      ),
                      InkWell(
                        onTap: () {
                          Navigator.pushReplacement(
                            context,
                            MaterialPageRoute(
                                builder: (context) => const QuizLevelsPage()),
                          );
                          // Your button press action here (e.g., print("Button pressed!"))
                        },
                        child: Button(
                          colors: [Colors.pinkAccent, Colors.red],
                          img: 'lib/images/exam.png',
                          name: 'Quiz',
                        ),
                      )
                    ],
                  )
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
