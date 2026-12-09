import 'package:flutter/material.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:percent_indicator/percent_indicator.dart';
import 'package:sign_lang_flut/pages/edit_profile.dart';
import 'package:sign_lang_flut/pages/navbar/drawer.dart';
import 'package:firebase_auth/firebase_auth.dart';

class profile extends StatefulWidget {
  final double val;
  profile({super.key, required this.val});

  @override
  State<profile> createState() => _profileState();
}

class _profileState extends State<profile> {
  String userName = "";
  int score = 0;
  double progress = 0;
  int level = 0;
  final FirebaseAuth _auth = FirebaseAuth.instance; // Instance of FirebaseAuth

  void initState() {
    super.initState();
    // Fetch user name on widget initialization (assuming user data is available)
    _fetchUserName();
  }

  Future<void> _fetchUserName() async {
    final user = _auth.currentUser;
    try {
      // Replace 'users' with your actual collection name
      final userDoc = await FirebaseFirestore.instance
          .collection('users')
          .doc(user?.uid)
          .get();
      if (userDoc.exists) {
        setState(
          () {
            userName = userDoc.data()!['name'] as String;
            score = userDoc.data()!['score'] as int;
            progress = userDoc.data()!['progress'];
            level = userDoc.data()!['level'] as int;
          },
        );
      } else {
        print("User document not found");
      }
    } on FirebaseException catch (e) {
      print("Error fetching user data: ${e.message}");
      // Handle potential Firebase errors here (e.g., show a snackbar to the user)
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: const MainDrawer(),
      appBar: AppBar(
        backgroundColor: Color.fromARGB(255, 238, 238, 238),
        leading: Builder(
          builder: (BuildContext context) {
            return IconButton(
              icon: const Icon(Icons.menu),
              style: ButtonStyle(
                iconSize: MaterialStateProperty.all(30),
                iconColor: MaterialStateProperty.all(
                    Theme.of(context).colorScheme.background),
              ),
              onPressed: () {
                Scaffold.of(context).openDrawer();
              },
              tooltip: MaterialLocalizations.of(context).openAppDrawerTooltip,
            );
          },
        ),
        title: Text(
          "         Your Profile",
          style: TextStyle(
              color: Theme.of(context).colorScheme.background,
              fontWeight: FontWeight.bold,
              fontSize: 25),
        ),
        actions: [
          IconButton(
            icon: Icon(
              Icons.person_rounded,
            ),
            style: ButtonStyle(
              iconSize: MaterialStateProperty.all(30),
              iconColor: MaterialStateProperty.all(
                  Theme.of(context).colorScheme.background),
            ),
            onPressed: () {},
          ),
        ],
      ),
      backgroundColor: Theme.of(context).colorScheme.background,
      body: SingleChildScrollView(
        child: Stack(
          children: [
            Positioned(
              top: 0,
              child: Container(
                width: 395,
                height: 420,
                decoration: const BoxDecoration(
                  color: Color.fromARGB(255, 238, 238, 238),
                  borderRadius: BorderRadius.only(
                    bottomLeft:
                        Radius.circular(60.0), // Adjust radius as needed
                    bottomRight: Radius.circular(60.0),
                  ),
                ),
              ),
            ),
            Column(
              children: [
                const SizedBox(
                  height: 40,
                ),
                Image.asset(
                  'lib/images/boy.png',
                  width: 120,
                  height: 120,
                ),
                const SizedBox(
                  height: 10,
                ),
                Text(
                  "Welcome, ${userName}",
                  style: TextStyle(
                      fontSize: 25,
                      fontWeight: FontWeight.bold,
                      color: Theme.of(context).colorScheme.background),
                ),
                const SizedBox(
                  height: 30,
                ),
                Center(
                  child: Container(
                    width: 340.0, // Adjust width as needed
                    height: 280.0, // Adjust height as needed
                    decoration: BoxDecoration(
                      color: Theme.of(context).colorScheme.surface,
                      borderRadius: BorderRadius.circular(30),
                    ),

                    child: Column(
                      children: [
                        Text(
                          'Your Progress',
                          style: TextStyle(
                              fontSize: 30,
                              fontWeight: FontWeight.bold,
                              color: Theme.of(context).colorScheme.secondary),
                        ),
                        SizedBox(
                          height: 20,
                        ),
                        CircularPercentIndicator(
                          progressColor: Colors.blue,
                          radius: 60.0,
                          lineWidth: 15.0,
                          percent: progress as double,
                          center: Text(
                            '${progress * 100}%',
                            style: TextStyle(
                                fontSize: 25,
                                fontWeight: FontWeight.bold,
                                color: Theme.of(context).colorScheme.secondary),
                          ),
                        ),
                        SizedBox(
                          height: 20,
                        ),
                        Text(
                          "Level ${level}",
                          style: TextStyle(
                              fontSize: 30,
                              fontWeight: FontWeight.bold,
                              color: Theme.of(context).colorScheme.secondary),
                        ),
                      ],
                    ),
                    // Optional: Add border or other decorations as desired
                  ),
                ),
                SizedBox(
                  height: 30,
                ),
                Container(
                  width: 350,
                  height: 150,
                  decoration: BoxDecoration(
                    color: Theme.of(context).colorScheme.surface,
                    borderRadius: BorderRadius.circular(30),
                  ),
                  child: Column(
                    children: [
                      Text(
                        'Achievements',
                        style: TextStyle(
                            fontSize: 30,
                            fontWeight: FontWeight.bold,
                            color: Theme.of(context).colorScheme.secondary),
                      ),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                        children: [
                          Image.asset(
                            'lib/images/1.png',
                            width: 80,
                            height: 80,
                          ),
                          Image.asset(
                            'lib/images/flame.png',
                            width: 80,
                            height: 80,
                          ),
                          Image.asset(
                            'lib/images/letter-a.png',
                            width: 80,
                            height: 80,
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                SizedBox(
                  height: 30,
                ),
                ElevatedButton(
                  onPressed: () {
                    Navigator.pushReplacement(
                      context,
                      MaterialPageRoute(
                          builder: (context) => EditProfilePage()),
                    );
                    // Add functionality to delete account here
                  },
                  style: ElevatedButton.styleFrom(
                    primary: Colors.red,
                    padding: EdgeInsets.symmetric(vertical: 12, horizontal: 24),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(30),
                    ),
                  ),
                  child: Text(
                    'Delete Account',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
                SizedBox(
                    height:
                        20), // Add space between delete button and bottom edge
              ],
            ),
          ],
        ),
      ),
    );
  }
}
