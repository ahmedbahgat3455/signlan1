import 'package:flutter/material.dart';
import 'package:sign_lang_flut/pages/navbar/drawer.dart';
import 'package:sign_lang_flut/pages/navbar/home_page.dart';
import 'package:sign_lang_flut/pages/reuseable/achivements.dart';

class Achivements extends StatelessWidget {
  const Achivements({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: const MainDrawer(),
      appBar: AppBar(
        backgroundColor: const Color.fromARGB(255, 120, 0, 255),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pushReplacement(
              context,
              MaterialPageRoute(
                builder: (context) => HomePage(name: "Home"),
              )),
          tooltip: MaterialLocalizations.of(context).backButtonTooltip,
        ),
      ),
      backgroundColor: Colors.black,
      body: SingleChildScrollView(
        child: Column(
          children: [
            Container(
              width: 400,
              height: 180,
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  begin:
                      Alignment.bottomRight, // Starting point of the gradient
                  end: Alignment.topRight, // Ending point of the gradient
                  colors: [
                    Color.fromARGB(255, 180, 0, 255),
                    Color.fromARGB(255, 120, 0, 255)
                  ], // List of colors for the transition
                ),
              ),
              child: Row(
                children: [
                  Column(
                    children: [
                      const SizedBox(
                        height: 40,
                      ),
                      const Row(
                        children: [
                          SizedBox(
                            width: 10,
                          ),
                          Text(
                            "My Honor",
                            style: TextStyle(
                                color: Colors.white,
                                fontSize: 40,
                                fontWeight: FontWeight.bold),
                          ),
                        ],
                      ),
                      Container(
                        width: 100,
                        height: 30,
                        decoration: BoxDecoration(
                            color: Colors.black,
                            borderRadius: BorderRadius.circular(20)),
                        child: const Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(
                              Icons.star_rate_rounded,
                              color: Colors.amber,
                            ),
                            Text(
                              "awards ",
                              style: TextStyle(
                                  color: Colors.amber,
                                  fontSize: 15,
                                  fontWeight: FontWeight.bold),
                            )
                          ],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(
                    width: 50,
                  ),
                  Image.asset(
                    "lib/images/bronze-medal.png",
                    width: 150,
                    height: 150,
                  )
                ],
              ),
            ),
            const Column(
              children: [
                SizedBox(
                  height: 20,
                ),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    AchievementsCard(imagePath: 'lib/images/badges1.png'),
                    SizedBox(
                      width: 10,
                    ),
                    AchievementsCard(imagePath: 'lib/images/badges2.png'),
                  ],
                ),
                SizedBox(
                  height: 20,
                ),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    AchievementsCard(imagePath: 'lib/images/badges3.png'),
                    SizedBox(
                      width: 10,
                    ),
                    AchievementsCard(imagePath: 'lib/images/badges4.png'),
                  ],
                ),
                SizedBox(
                  height: 20,
                ),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    AchievementsCard(imagePath: 'lib/images/badges5.png'),
                    SizedBox(
                      width: 10,
                    ),
                    AchievementsCard(imagePath: 'lib/images/badges6.png'),
                  ],
                )
              ],
            ),
          ],
        ),
      ),
    );
  }
}
