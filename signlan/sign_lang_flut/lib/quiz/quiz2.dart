import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';
import 'package:sign_lang_flut/pages/navbar/drawer.dart';
import 'package:sign_lang_flut/pages/navbar/profile.dart';
import 'package:sign_lang_flut/pages/reuseable/allahynawar_yahandasa.dart';

class QuizPage2 extends StatefulWidget {
  const QuizPage2({super.key});

  @override
  _QuizPage2State createState() => _QuizPage2State();
}

class _QuizPage2State extends State {
  bool completed = false;
  List<Map<String, dynamic>> easy = [
    {
      'image': 'lib/quiz/images/eat.png',
      'correctAnswer': 'eat',
      'options': ['oh no', 'eat', 'hello', 'goodbye'],
    },
    {
      'image': 'lib/quiz/images/hello.png',
      'correctAnswer': 'hello',
      'options': ['hello', 'goodbye', 'no', 'yes'],
    },
    {
      'image': 'lib/quiz/images/loser.png',
      'correctAnswer': 'loser',
      'options': ['hello', 'goobye', 'loser', 'yes'],
    },
    {
      'image': 'lib/quiz/images/thank-you.png',
      'correctAnswer': 'thank you',
      'options': ['hello', 'goodbye', 'no', 'thank you'],
    },
    // Add more easy as needed
  ];

  int currentQuestionIndex = 0;
  int score = 0;

  void checkAnswer(String selectedAnswer) async {
    String correctAnswer = easy[currentQuestionIndex]['correctAnswer'];
    if (score < 40) {
      // Check if the score is less than 40
      if (selectedAnswer == correctAnswer) {
        setState(() {
          score = score + 10;
        });
      }
    }

    if (score >= 40) {
      // Check if the score reaches or exceeds 40
      final user = FirebaseAuth.instance.currentUser;
      if (user != null) {
        try {
          await FirebaseFirestore.instance
              .collection('users')
              .doc(user.uid)
              .collection('levels')
              .doc('intermediate') // Assuming the level ID is 'easy'
              .update({'status': true});
          await FirebaseFirestore.instance
              .collection('users')
              .doc(user.uid)
              .update({
            'level': 2,
            'progress': 0.50
          }); // Update the level status to true
          print('Level status updated to true.');
        } catch (e) {
          print('Error updating level status: $e');
        }
      }
    }

    goToNextQuestion();
  }

  void goToNextQuestion() async {
    if (currentQuestionIndex < easy.length - 1) {
      setState(() {
        currentQuestionIndex++;
      });
    } else {
      // Calculate total score
      int totalScore = score;

      // Save the score to Firestore
      final user = FirebaseAuth.instance.currentUser;
      if (user != null) {
        try {
          await FirebaseFirestore.instance
              .collection('users')
              .doc(user.uid)
              .update({'score': totalScore});
          print('Score saved successfully to Firestore.');
        } catch (e) {
          print('Error saving score to Firestore: $e');
        }
      }

      // Navigate to the congratulatory screen
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (context) => Congrat(val: score)),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: MainDrawer(),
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
            icon: Icon(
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
                MaterialPageRoute(builder: (context) => profile(val: 0.557)),
              );
            },
          ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Expanded(
              child: Center(
                child: Image.asset(
                  easy[currentQuestionIndex]['image'],
                  width: 300,
                  height: 300,
                ),
              ),
            ),
            // SizedBox(height: 10), // Spacing between image and buttons
            Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                ElevatedButton(
                  onPressed: () {
                    checkAnswer(easy[currentQuestionIndex]['options'][0]);
                  },
                  style: ElevatedButton.styleFrom(
                    foregroundColor: Colors.white,
                    backgroundColor: Colors.blue, // Text color
                    padding: EdgeInsets.symmetric(
                        horizontal: 20, vertical: 10), // Button padding
                    shape: RoundedRectangleBorder(
                      borderRadius:
                          BorderRadius.circular(10), // Button border radius
                    ),
                  ),
                  child: Text(easy[currentQuestionIndex]['options'][0]),
                ),
                SizedBox(height: 10), // Spacing between buttons
                ElevatedButton(
                  onPressed: () {
                    checkAnswer(easy[currentQuestionIndex]['options'][1]);
                  },
                  style: ElevatedButton.styleFrom(
                    foregroundColor: Colors.white,
                    backgroundColor: Colors.blue, // Text color
                    padding: EdgeInsets.symmetric(
                        horizontal: 20, vertical: 10), // Button padding
                    shape: RoundedRectangleBorder(
                      borderRadius:
                          BorderRadius.circular(10), // Button border radius
                    ),
                  ),
                  child: Text(easy[currentQuestionIndex]['options'][1]),
                ),
                SizedBox(height: 20), // Spacing between button pairs
                ElevatedButton(
                  onPressed: () {
                    checkAnswer(easy[currentQuestionIndex]['options'][2]);
                  },
                  style: ElevatedButton.styleFrom(
                    foregroundColor: Colors.white,
                    backgroundColor: Colors.blue, // Text color
                    padding: EdgeInsets.symmetric(
                        horizontal: 20, vertical: 10), // Button padding
                    shape: RoundedRectangleBorder(
                      borderRadius:
                          BorderRadius.circular(10), // Button border radius
                    ),
                  ),
                  child: Text(easy[currentQuestionIndex]['options'][2]),
                ),
                SizedBox(height: 10), // Spacing between buttons
                ElevatedButton(
                  onPressed: () {
                    checkAnswer(easy[currentQuestionIndex]['options'][3]);
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue, // Background color
                    foregroundColor: Colors.white, // Text color
                    padding: EdgeInsets.symmetric(
                        horizontal: 20, vertical: 10), // Button padding
                    shape: RoundedRectangleBorder(
                      borderRadius:
                          BorderRadius.circular(10), // Button border radius
                    ),
                  ),
                  child: Text(easy[currentQuestionIndex]['options'][3]),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
