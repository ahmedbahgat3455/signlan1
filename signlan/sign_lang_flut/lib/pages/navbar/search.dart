// ignore_for_file: camel_case_types

import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';
import 'package:sign_lang_flut/pages/navbar/contact_us.dart';
import 'package:sign_lang_flut/pages/navbar/drawer.dart';
import 'package:sign_lang_flut/pages/navbar/profile.dart';

class Search_Page extends StatefulWidget {
  const Search_Page({super.key});

  @override
  State<Search_Page> createState() => _Search_PageState();
}

class _Search_PageState extends State<Search_Page> {
  String imageName = '';

  List<String> imgList = [
    'hello',
    'family',
    'goodbye',
    'house',
    'no',
  ];

  Widget getImageWidget() {
    if (imageName.isEmpty) {
      return Container(
        margin: const EdgeInsets.only(top: 0, bottom: 0, left: 20, right: 20),
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.primary,
          borderRadius: BorderRadius.circular(15),
        ),
        child: const Center(
          // Center the icon within the container
          child: Icon(
            Icons.photo_size_select_actual_rounded, // Choose your desired icon
            size: 120.0, // Adjust icon size as needed
          ),
        ),
      );
    } else if (imageName.isNotEmpty && imgList.contains(imageName)) {
      return Image.asset(
        'lib/images/$imageName.jpg',
        fit: BoxFit.cover,
      );
    } else {
      // If imageName is empty or not found in imgList, return a default widget
      return SingleChildScrollView(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            Container(
              margin:
                  const EdgeInsets.only(top: 0, bottom: 0, left: 20, right: 20),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  Lottie.asset(
                    'lib/assets/error.json', // Path to your Lottie animation file
                    height: 250,
                    width: 250,
                  ),
                  // Add space between animation and texts
                  Text(
                    'Error:', // First line of text
                    style: TextStyle(
                      fontSize: 40,
                      fontWeight: FontWeight.bold,
                      color: Theme.of(context).colorScheme.secondary,
                    ),
                  ),
                  Text(
                    'No Image Found', // Second line of text
                    style: TextStyle(
                      fontSize: 22,
                      color: Theme.of(context).colorScheme.secondary,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
            ),
            SizedBox(
                height:
                    20), // Add some space between the feedback button and the error message
            ElevatedButton(
  onPressed: () {
    Navigator.pushReplacement(
                  context,
                  MaterialPageRoute(
                    builder: (context) => ContactUs(),
                  ),
                );
    // Implement feedback functionality here
  },
  child: Text('Give Feedback'),
  style: ElevatedButton.styleFrom(
    backgroundColor: Theme.of(context).colorScheme.secondary, // Set background color
    disabledForegroundColor: Colors.white.withOpacity(0.38), disabledBackgroundColor: Colors.white.withOpacity(0.12), // Set text color
    shape: RoundedRectangleBorder( // Change button shape
      borderRadius: BorderRadius.circular(10.0), // Set corner radius
    ),
  ),
),

          ],
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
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
                MaterialPageRoute(
                    builder: (context) => profile(val: 0.557)),
              );
            },
          ),
        ],
      ),
      drawer: MainDrawer(),
      backgroundColor: Theme.of(context).colorScheme.background,
      body: Column(
        children: [
          Padding(
            padding:
                const EdgeInsets.all(15.0), // Adjust margin values as needed
            child: TextFormField(
              decoration: InputDecoration(
                filled: true,
                fillColor: Theme.of(context).colorScheme.primaryContainer,
                border: OutlineInputBorder(
                  borderRadius:
                      BorderRadius.circular(15.0), // Adjust the radius
                  borderSide: BorderSide.none, // Hide the border
                ),
                hintText: 'Search for an image', // Add hint text
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 20.0,
                  vertical: 15.0, // Adjust padding values
                ),
                prefixIcon: const Icon(Icons.search), // Add search icon
              ),
              // Other TextFormField properties...
              onFieldSubmitted: (value) {
                setState(() {
                  imageName = value;
                });
              },
            ),
          ),
          const SizedBox(height: 20),
          Expanded(
            child: Padding(
              padding: const EdgeInsets.all(20.0),
              child: getImageWidget(),
            ),
          ),
        ],
      ),
    );
  }
}
