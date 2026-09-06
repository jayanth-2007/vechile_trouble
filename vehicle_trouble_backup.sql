-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: vehicle_trouble
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admins`
--

DROP TABLE IF EXISTS `admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admins` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `role` varchar(50) DEFAULT 'admin',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admins`
--

LOCK TABLES `admins` WRITE;
/*!40000 ALTER TABLE `admins` DISABLE KEYS */;
INSERT INTO `admins` VALUES (1,'Admin User','admin@gmail.com','9999988888','admin','2026-07-31 11:14:42');
/*!40000 ALTER TABLE `admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `booking_timeline`
--

DROP TABLE IF EXISTS `booking_timeline`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `booking_timeline` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `status` varchar(50) DEFAULT NULL,
  `remarks` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `booking_id` (`booking_id`),
  CONSTRAINT `booking_timeline_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=157 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `booking_timeline`
--

LOCK TABLES `booking_timeline` WRITE;
/*!40000 ALTER TABLE `booking_timeline` DISABLE KEYS */;
INSERT INTO `booking_timeline` VALUES (102,111,'assigned','Nearby mechanic assigned automatically','2026-08-31 12:54:17'),(103,112,'completed','Payment verified successfully','2026-08-31 12:55:36'),(104,113,'assigned','Nearby mechanic assigned automatically','2026-08-31 12:56:14'),(105,114,'assigned','Nearby mechanic assigned automatically','2026-08-31 12:56:40'),(106,114,'assigned','Payment verified successfully','2026-08-31 12:57:05'),(107,115,'pending','Booking created and awaiting mechanic assignment','2026-08-31 12:57:33'),(108,115,'pending','Payment verified successfully','2026-08-31 12:58:01'),(109,116,'pending','Booking created and awaiting mechanic assignment','2026-08-31 12:58:32'),(110,116,'pending','Payment verified successfully','2026-08-31 12:59:00'),(111,117,'pending','Booking created and awaiting mechanic assignment','2026-09-02 14:15:45'),(112,117,'pending','Payment verified successfully','2026-09-02 14:16:24'),(113,115,'assigned','Status updated by Admin from pending','2026-09-02 14:20:26'),(114,115,'accepted','Mechanic accepted job','2026-09-02 14:21:10'),(115,115,'on_the_way','Mechanic is on the way to your location','2026-09-02 14:21:14'),(116,115,'arrived','Mechanic has arrived at location','2026-09-02 14:21:47'),(117,115,'started','Service started','2026-09-02 14:21:51'),(118,111,'accepted','Mechanic accepted job','2026-09-02 14:22:58'),(119,111,'on_the_way','Mechanic is on the way to your location','2026-09-02 14:23:00'),(120,111,'arrived','Mechanic has arrived at location','2026-09-02 14:23:03'),(121,111,'started','Service started','2026-09-02 14:23:08'),(122,114,'accepted','Mechanic accepted job','2026-09-02 14:24:11'),(123,114,'on_the_way','Mechanic is on the way to your location','2026-09-02 14:24:15'),(124,114,'arrived','Mechanic has arrived at location','2026-09-02 14:24:18'),(125,114,'started','Service started','2026-09-02 14:24:21'),(126,113,'accepted','Mechanic accepted job','2026-09-02 14:24:50'),(127,113,'on_the_way','Mechanic is on the way to your location','2026-09-02 14:24:52'),(128,113,'arrived','Mechanic has arrived at location','2026-09-02 14:24:56'),(129,113,'started','Service started','2026-09-02 14:24:58'),(130,111,'completed','Status updated by Admin from started','2026-09-02 14:26:10'),(131,113,'completed','Status updated by Admin from started','2026-09-02 14:27:55'),(132,114,'completed','Status updated by Admin from started','2026-09-02 14:27:59'),(133,115,'completed','Status updated by Admin from started','2026-09-02 14:28:04'),(134,117,'assigned','Status updated by Admin from pending','2026-09-02 14:28:26'),(135,118,'pending','Booking created and awaiting mechanic assignment','2026-09-03 12:57:38'),(136,119,'pending','Booking created and awaiting mechanic assignment','2026-09-03 12:58:17'),(137,120,'pending','Booking created and awaiting mechanic assignment','2026-09-03 14:25:01'),(138,120,'inspecting','Mechanic started comprehensive vehicle diagnostics','2026-09-03 14:25:01'),(139,120,'inspecting','Mechanic created quotation #1 for ₹2900.00','2026-09-03 14:25:01'),(140,120,'inspecting','Customer approved Quote #1 (₹2900.00). Awaiting payment.','2026-09-03 14:25:01'),(141,120,'inspecting','Payment of ₹2900.00 verified successfully for Quote #1','2026-09-03 14:25:01'),(142,121,'pending','Booking created and awaiting mechanic assignment','2026-09-03 14:29:55'),(143,121,'inspecting','Mechanic started comprehensive vehicle diagnostics','2026-09-03 14:29:55'),(144,121,'inspecting','Mechanic created quotation #2 for ₹2900.00','2026-09-03 14:29:55'),(145,121,'inspecting','Customer approved Quote #2 (₹2900.00). Awaiting payment.','2026-09-03 14:29:55'),(146,121,'inspecting','Payment of ₹2900.00 verified successfully for Quote #2','2026-09-03 14:29:56'),(147,121,'completed','Replaced battery and conducted test drive. Engine running normal.','2026-09-03 14:29:56'),(148,122,'pending','Booking created and awaiting mechanic assignment','2026-09-03 14:32:12'),(149,120,'assigned','Status updated by Admin from inspecting','2026-09-03 14:33:05'),(150,117,'accepted','Mechanic accepted job','2026-09-03 14:33:59'),(151,117,'on_the_way','Mechanic is on the way to your location','2026-09-03 14:34:03'),(152,117,'arrived','Mechanic has arrived at location','2026-09-03 14:34:05'),(153,117,'inspecting','Mechanic started vehicle inspection','2026-09-03 14:34:08'),(154,117,'inspecting','Mechanic created quotation #3 for ₹4400.00','2026-09-03 14:34:56'),(155,117,'started','Service started','2026-09-03 14:35:01'),(156,117,'started','Payment of ₹4400.00 verified successfully for Quote #3','2026-09-03 14:35:58');
/*!40000 ALTER TABLE `booking_timeline` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `bookings`
--

DROP TABLE IF EXISTS `bookings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bookings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_email` varchar(120) NOT NULL,
  `customer_name` varchar(100) NOT NULL,
  `service_type` varchar(50) NOT NULL,
  `vehicle_type` varchar(50) NOT NULL,
  `location` varchar(255) NOT NULL,
  `issue_text` text,
  `status` varchar(50) DEFAULT 'pending',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `assigned_mechanic_email` varchar(120) DEFAULT NULL,
  `latitude` decimal(10,7) DEFAULT NULL,
  `longitude` decimal(10,7) DEFAULT NULL,
  `payment_status` enum('pending','paid','not_required') DEFAULT 'not_required',
  `amount` int DEFAULT NULL,
  `fuel_type` varchar(20) DEFAULT NULL,
  `litres` decimal(6,2) DEFAULT NULL,
  `subscription_type` varchar(30) DEFAULT NULL,
  `subscription_start` date DEFAULT NULL,
  `subscription_end` date DEFAULT NULL,
  `remaining_washes` int DEFAULT '0',
  `is_subscription` tinyint(1) DEFAULT '0',
  `assigned_at` timestamp NULL DEFAULT NULL,
  `completed_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=123 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bookings`
--

LOCK TABLES `bookings` WRITE;
/*!40000 ALTER TABLE `bookings` DISABLE KEYS */;
INSERT INTO `bookings` VALUES (111,'ichi@bleach.anime.in','ichigo kuraski','mechanic','Car','Doodhbowli, Ward 53 Doodh Bowli, Greater Hyderabad Municipal Corporation South Zone, Hyderabad, Bahadurpura mandal, Hyderabad, Telangana, 500064, India','','completed','2026-08-31 12:54:17','mechanic1@gmail.com',17.3573356,78.4609455,'not_required',NULL,'',NULL,'one_time',NULL,NULL,0,0,'2026-08-31 12:54:17',NULL),(112,'ichi@bleach.anime.in','ichigo kuraski','car_wash','Car','Subscription Plan',NULL,'completed','2026-08-31 12:55:11','',0.0000000,0.0000000,'paid',129900,NULL,NULL,'premium','2026-08-31','2026-09-30',8,1,NULL,'2026-08-31 12:55:36'),(113,'ichi@bleach.anime.in','ichigo kuraski','car_wash','Car','Phase 3, KPHB Colony, Ward 115 Balaji Nagar, Greater Hyderabad Municipal Corporation West Zone, Hyderabad, Kukatpally mandal, Medchal–Malkajgiri, Telangana, 500072, India','','completed','2026-08-31 12:56:14','mechanic2@gmail.com',17.4935894,78.4014288,'paid',0,'',NULL,'one_time',NULL,NULL,0,0,'2026-08-31 12:56:14',NULL),(114,'ichi@bleach.anime.in','ichigo kuraski','battery','Car','Phase 3, KPHB Colony, Ward 115 Balaji Nagar, Greater Hyderabad Municipal Corporation West Zone, Hyderabad, Kukatpally mandal, Medchal–Malkajgiri, Telangana, 500072, India','','completed','2026-08-31 12:56:40','mechanic@gmail.com',17.4935845,78.4014185,'paid',39900,'',NULL,'one_time',NULL,NULL,0,0,'2026-08-31 12:56:40',NULL),(115,'ichi@bleach.anime.in','ichigo kuraski','tire_repair','Car','Phase 3, KPHB Colony, Ward 115 Balaji Nagar, Greater Hyderabad Municipal Corporation West Zone, Hyderabad, Kukatpally mandal, Medchal–Malkajgiri, Telangana, 500072, India','','completed','2026-08-31 12:57:33','chary@vt.mc.in',17.4935670,78.4013424,'paid',14900,'',NULL,'one_time',NULL,NULL,0,0,NULL,NULL),(116,'ichi@bleach.anime.in','ichigo kuraski','towing','Car','Jain Heritage School, Masjid Banda Road, Masjid Banda, Ward 106 Serilingampally, Greater Hyderabad Municipal Corporation West Zone, Hyderabad, Serilingampalle mandal, Ranga Reddy, Telangana, 500084, India','','pending','2026-08-31 12:58:32',NULL,17.4646342,78.3445409,'paid',99900,'',NULL,'one_time',NULL,NULL,0,0,NULL,NULL),(117,'ichi@bleach.anime.in','ichigo kuraski','refuel','Car','QSpiders Hyderabad (KPHB), Road Number 2, Phase 3, KPHB Colony, Ward 115 Balaji Nagar, Greater Hyderabad Municipal Corporation West Zone, Hyderabad, Kukatpally mandal, Medchal–Malkajgiri, Telangana, 500072, India','','started','2026-09-02 14:15:45','chary@vt.mc.in',17.4935798,78.4010853,'paid',440000,'',20.00,'one_time',NULL,NULL,0,0,NULL,NULL),(118,'24r11a66j3@gcet.edu.in','manne jayanth','mechanic','Car','Madhapur, Hyderabad','Engine smoking and battery drained completely','pending','2026-09-03 12:57:38',NULL,17.4483000,78.3915000,'not_required',NULL,NULL,NULL,'one_time',NULL,NULL,0,0,NULL,NULL),(119,'24r11a66j3@gcet.edu.in','manne jayanth','mechanic','Car','Madhapur, Hyderabad','Engine smoking and battery drained completely','accepted','2026-09-03 12:58:17','mechanic@gmail.com',17.4483000,78.3915000,'not_required',NULL,NULL,NULL,'one_time',NULL,NULL,0,0,NULL,NULL),(120,'24r11a66j3@gcet.edu.in','manne jayanth','mechanic','Car','Madhapur, Hyderabad','Engine smoking and battery drained completely','assigned','2026-09-03 14:25:01','mechanic@gmail.com',17.4483000,78.3915000,'paid',290000,NULL,NULL,'one_time',NULL,NULL,0,0,NULL,NULL),(121,'24r11a66j3@gcet.edu.in','manne jayanth','mechanic','Car','Madhapur, Hyderabad','Engine smoking and battery drained completely','completed','2026-09-03 14:29:55','mechanic@gmail.com',17.4483000,78.3915000,'paid',290000,NULL,NULL,'one_time',NULL,NULL,0,0,NULL,'2026-09-03 14:29:56'),(122,'ichi@bleach.anime.in','ichigo kuraski','mechanic','Car','QSpiders Hyderabad (KPHB), Road Number 2, Phase 3, KPHB Colony, Ward 115 Balaji Nagar, Greater Hyderabad Municipal Corporation West Zone, Hyderabad, Kukatpally mandal, Medchal–Malkajgiri, Telangana, 500072, India','','pending','2026-09-03 14:32:12',NULL,17.4936333,78.4010974,'not_required',NULL,'',NULL,'one_time',NULL,NULL,0,0,NULL,NULL);
/*!40000 ALTER TABLE `bookings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mechanic_locations`
--

DROP TABLE IF EXISTS `mechanic_locations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `mechanic_locations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `mechanic_email` varchar(120) DEFAULT NULL,
  `booking_id` int DEFAULT NULL,
  `latitude` double DEFAULT NULL,
  `longitude` double DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=173 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `mechanic_locations`
--

LOCK TABLES `mechanic_locations` WRITE;
/*!40000 ALTER TABLE `mechanic_locations` DISABLE KEYS */;
INSERT INTO `mechanic_locations` VALUES (1,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-06 05:06:57'),(2,'mechanic@gmail.com',22,17.5312825,78.620086,'2026-08-06 05:07:02'),(3,'mechanic@gmail.com',22,17.529656875,78.621711625,'2026-08-06 05:07:06'),(4,'mechanic@gmail.com',22,17.52827509375,78.62309340625,'2026-08-06 05:07:11'),(5,'mechanic@gmail.com',22,17.5271005796875,78.6242679203125,'2026-08-06 05:07:16'),(6,'mechanic@gmail.com',22,17.526102242734375,78.62526625726562,'2026-08-06 05:07:20'),(7,'mechanic@gmail.com',22,17.525253656324217,78.62611484367578,'2026-08-06 05:07:24'),(8,'mechanic@gmail.com',22,17.524532357875586,78.62683614212442,'2026-08-06 05:07:29'),(9,'mechanic@gmail.com',22,17.523919254194247,78.62744924580575,'2026-08-06 05:07:33'),(10,'mechanic@gmail.com',22,17.52339811606511,78.62797038393488,'2026-08-06 05:07:38'),(11,'mechanic@gmail.com',22,17.522955148655342,78.62841335134465,'2026-08-06 05:07:42'),(12,'mechanic@gmail.com',22,17.522578626357042,78.62878987364294,'2026-08-06 05:07:47'),(13,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-06 05:07:55'),(14,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-06 05:08:02'),(15,'mechanic@gmail.com',22,17.5312825,78.620086,'2026-08-06 05:08:07'),(16,'mechanic@gmail.com',22,17.529656875,78.621711625,'2026-08-06 05:08:11'),(17,'mechanic@gmail.com',22,17.52827509375,78.62309340625,'2026-08-06 05:08:16'),(18,'mechanic@gmail.com',22,17.5271005796875,78.6242679203125,'2026-08-06 05:08:20'),(19,'mechanic@gmail.com',22,17.526102242734375,78.62526625726562,'2026-08-06 05:08:25'),(20,'mechanic@gmail.com',22,17.525253656324217,78.62611484367578,'2026-08-06 05:08:29'),(21,'mechanic@gmail.com',22,17.524532357875586,78.62683614212442,'2026-08-06 05:08:34'),(22,'mechanic@gmail.com',22,17.523919254194247,78.62744924580575,'2026-08-06 05:08:38'),(23,'mechanic@gmail.com',22,17.52339811606511,78.62797038393488,'2026-08-06 05:08:43'),(24,'mechanic@gmail.com',22,17.522955148655342,78.62841335134465,'2026-08-06 05:08:47'),(25,'mechanic@gmail.com',22,17.522578626357042,78.62878987364294,'2026-08-06 05:08:52'),(26,'mechanic@gmail.com',22,17.522258582403484,78.62910991759651,'2026-08-06 05:08:56'),(27,'mechanic@gmail.com',22,17.52198654504296,78.62938195495703,'2026-08-06 05:09:01'),(28,'mechanic@gmail.com',22,17.521755313286516,78.62961318671347,'2026-08-06 05:09:05'),(29,'mechanic@gmail.com',22,17.521558766293538,78.62980973370645,'2026-08-06 05:09:10'),(30,'mechanic@gmail.com',22,17.521391701349508,78.62997679865049,'2026-08-06 05:09:14'),(31,'mechanic@gmail.com',22,17.52124969614708,78.63011880385291,'2026-08-06 05:09:19'),(32,'mechanic@gmail.com',22,17.521128991725018,78.63023950827497,'2026-08-06 05:09:23'),(33,'mechanic@gmail.com',22,17.521026392966263,78.63034210703373,'2026-08-06 05:09:28'),(34,'mechanic@gmail.com',22,17.520939184021323,78.63042931597866,'2026-08-06 05:09:32'),(35,'mechanic@gmail.com',22,17.520865056418124,78.63050344358186,'2026-08-06 05:09:37'),(36,'mechanic@gmail.com',22,17.520802047955407,78.63056645204458,'2026-08-06 05:09:41'),(37,'mechanic@gmail.com',22,17.520748490762095,78.63062000923789,'2026-08-06 05:09:46'),(38,'mechanic@gmail.com',22,17.52070296714778,78.6306655328522,'2026-08-06 05:09:50'),(39,'mechanic@gmail.com',22,17.520664272075614,78.63070422792437,'2026-08-06 05:09:55'),(40,'mechanic@gmail.com',22,17.52063138126427,78.63073711873571,'2026-08-06 05:09:59'),(41,'mechanic@gmail.com',22,17.52060342407463,78.63076507592535,'2026-08-06 05:10:04'),(42,'mechanic@gmail.com',22,17.520579660463433,78.63078883953655,'2026-08-06 05:10:08'),(43,'mechanic@gmail.com',22,17.52055946139392,78.63080903860606,'2026-08-06 05:10:13'),(44,'mechanic@gmail.com',22,17.52054229218483,78.63082620781515,'2026-08-06 05:10:17'),(45,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-12 12:40:57'),(46,'mechanic@gmail.com',22,17.5312825,78.620086,'2026-08-12 12:41:01'),(47,'mechanic@gmail.com',22,17.529656875,78.621711625,'2026-08-12 12:41:06'),(48,'mechanic@gmail.com',34,17.5062837,78.3882229,'2026-08-12 12:41:14'),(49,'mechanic@gmail.com',34,17.5043712,78.3901354,'2026-08-12 12:41:18'),(50,'mechanic@gmail.com',34,17.502745575000002,78.39176102500001,'2026-08-12 12:41:23'),(51,'mechanic@gmail.com',34,17.501363793750002,78.39314280625001,'2026-08-12 12:41:27'),(52,'mechanic@gmail.com',34,17.5001892796875,78.39431732031251,'2026-08-12 12:41:32'),(53,'mechanic@gmail.com',34,17.499190942734376,78.39531565726563,'2026-08-12 12:41:36'),(54,'mechanic@gmail.com',34,17.49834235632422,78.39616424367578,'2026-08-12 12:41:41'),(55,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-14 13:13:56'),(56,'mechanic@gmail.com',22,17.5312825,78.620086,'2026-08-14 13:14:00'),(57,'mechanic@gmail.com',22,17.529656875,78.621711625,'2026-08-14 13:14:05'),(58,'mechanic@gmail.com',22,17.52827509375,78.62309340625,'2026-08-14 13:14:09'),(59,'mechanic@gmail.com',34,17.5062837,78.3882229,'2026-08-14 13:14:15'),(60,'mechanic@gmail.com',34,17.5043712,78.3901354,'2026-08-14 13:14:20'),(61,'mechanic@gmail.com',34,17.502745575000002,78.39176102500001,'2026-08-14 13:14:24'),(62,'mechanic@gmail.com',34,17.501363793750002,78.39314280625001,'2026-08-14 13:14:29'),(63,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-14 13:14:38'),(64,'mechanic@gmail.com',22,17.5312825,78.620086,'2026-08-14 13:14:42'),(65,'mechanic@gmail.com',22,17.529656875,78.621711625,'2026-08-14 13:14:47'),(66,'mechanic@gmail.com',22,17.52827509375,78.62309340625,'2026-08-14 13:14:51'),(67,'mechanic@gmail.com',22,17.5271005796875,78.6242679203125,'2026-08-14 13:14:56'),(68,'mechanic@gmail.com',22,17.526102242734375,78.62526625726562,'2026-08-14 13:15:00'),(69,'mechanic@gmail.com',22,17.525253656324217,78.62611484367578,'2026-08-14 13:15:05'),(70,'mechanic@gmail.com',22,17.533195,78.6181735,'2026-08-14 13:15:10'),(71,'mechanic@gmail.com',22,17.5312825,78.620086,'2026-08-14 13:15:15'),(72,'mechanic@gmail.com',22,17.529656875,78.621711625,'2026-08-14 13:15:19'),(73,'mechanic@gmail.com',NULL,17.529656875,78.621711625,'2026-08-14 13:15:21'),(74,'mechanic@gmail.com',22,17.52827509375,78.62309340625,'2026-08-14 13:15:24'),(75,'mechanic@gmail.com',22,17.5271005796875,78.6242679203125,'2026-08-14 13:15:28'),(76,'mechanic@gmail.com',22,17.526102242734375,78.62526625726562,'2026-08-14 13:15:33'),(77,'mechanic@gmail.com',22,17.525253656324217,78.62611484367578,'2026-08-14 13:15:37'),(78,'mechanic@gmail.com',22,17.524532357875586,78.62683614212442,'2026-08-14 13:15:42'),(79,'mechanic@gmail.com',22,17.523919254194247,78.62744924580575,'2026-08-14 13:15:46'),(80,'mechanic@gmail.com',34,17.5062837,78.3882229,'2026-08-14 13:15:53'),(81,'mechanic@gmail.com',34,17.5043712,78.3901354,'2026-08-14 13:15:57'),(82,'mechanic@gmail.com',34,17.502745575000002,78.39176102500001,'2026-08-14 13:16:02'),(83,'mechanic@gmail.com',34,17.501363793750002,78.39314280625001,'2026-08-14 13:16:06'),(84,'mechanic@gmail.com',34,17.5062837,78.3882229,'2026-08-14 13:16:12'),(85,'mechanic@gmail.com',34,17.5043712,78.3901354,'2026-08-14 13:16:16'),(86,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:35:53'),(87,'mechanic1@gmail.com',68,17.504367000000002,78.39058490000001,'2026-08-29 13:35:58'),(88,'mechanic1@gmail.com',68,17.502741375000003,78.39221052500001,'2026-08-29 13:36:02'),(89,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:36:09'),(90,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:36:17'),(91,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:36:25'),(92,'mechanic1@gmail.com',68,17.504367000000002,78.39058490000001,'2026-08-29 13:36:29'),(93,'mechanic1@gmail.com',68,17.502741375000003,78.39221052500001,'2026-08-29 13:36:34'),(94,'mechanic1@gmail.com',68,17.501359593750003,78.39359230625001,'2026-08-29 13:36:38'),(95,'mechanic1@gmail.com',68,17.5001850796875,78.39476682031251,'2026-08-29 13:36:43'),(96,'mechanic1@gmail.com',68,17.499186742734377,78.39576515726563,'2026-08-29 13:36:47'),(97,'mechanic1@gmail.com',68,17.49833815632422,78.39661374367579,'2026-08-29 13:36:52'),(98,'mechanic1@gmail.com',68,17.497616857875588,78.39733504212442,'2026-08-29 13:36:56'),(99,'mechanic1@gmail.com',68,17.49700375419425,78.39794814580576,'2026-08-29 13:37:01'),(100,'mechanic1@gmail.com',68,17.496482616065112,78.39846928393489,'2026-08-29 13:37:05'),(101,'mechanic1@gmail.com',68,17.496039648655344,78.39891225134465,'2026-08-29 13:37:10'),(102,'mechanic1@gmail.com',68,17.495663126357044,78.39928877364295,'2026-08-29 13:37:14'),(103,'mechanic1@gmail.com',68,17.495343082403487,78.39960881759652,'2026-08-29 13:37:19'),(104,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:37:25'),(105,'mechanic1@gmail.com',68,17.504367000000002,78.39058490000001,'2026-08-29 13:37:30'),(106,'mechanic1@gmail.com',68,17.502741375000003,78.39221052500001,'2026-08-29 13:37:34'),(107,'mechanic1@gmail.com',68,17.501359593750003,78.39359230625001,'2026-08-29 13:37:39'),(108,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:37:43'),(109,'mechanic1@gmail.com',68,17.504367000000002,78.39058490000001,'2026-08-29 13:37:48'),(110,'mechanic1@gmail.com',68,17.502741375000003,78.39221052500001,'2026-08-29 13:37:52'),(111,'mechanic1@gmail.com',68,17.501359593750003,78.39359230625001,'2026-08-29 13:37:57'),(112,'mechanic1@gmail.com',68,17.5001850796875,78.39476682031251,'2026-08-29 13:38:01'),(113,'mechanic1@gmail.com',68,17.499186742734377,78.39576515726563,'2026-08-29 13:38:06'),(114,'mechanic1@gmail.com',68,17.49833815632422,78.39661374367579,'2026-08-29 13:38:10'),(115,'mechanic1@gmail.com',68,17.497616857875588,78.39733504212442,'2026-08-29 13:38:15'),(116,'mechanic1@gmail.com',68,17.49700375419425,78.39794814580576,'2026-08-29 13:38:19'),(117,'mechanic1@gmail.com',68,17.496482616065112,78.39846928393489,'2026-08-29 13:38:24'),(118,'mechanic1@gmail.com',68,17.496039648655344,78.39891225134465,'2026-08-29 13:38:28'),(119,'mechanic1@gmail.com',68,17.495663126357044,78.39928877364295,'2026-08-29 13:38:33'),(120,'mechanic1@gmail.com',68,17.495343082403487,78.39960881759652,'2026-08-29 13:38:37'),(121,'mechanic1@gmail.com',68,17.495071045042963,78.39988085495703,'2026-08-29 13:38:42'),(122,'mechanic1@gmail.com',68,17.494839813286518,78.40011208671348,'2026-08-29 13:38:46'),(123,'mechanic1@gmail.com',68,17.49464326629354,78.40030863370646,'2026-08-29 13:38:51'),(124,'mechanic1@gmail.com',68,17.49447620134951,78.4004756986505,'2026-08-29 13:38:55'),(125,'mechanic1@gmail.com',68,17.494334196147083,78.40061770385292,'2026-08-29 13:39:00'),(126,'mechanic1@gmail.com',68,17.49421349172502,78.40073840827498,'2026-08-29 13:39:04'),(127,'mechanic1@gmail.com',68,17.49411089296627,78.40084100703373,'2026-08-29 13:39:09'),(128,'mechanic1@gmail.com',68,17.49402368402133,78.40092821597867,'2026-08-29 13:39:13'),(129,'mechanic1@gmail.com',68,17.49394955641813,78.40100234358187,'2026-08-29 13:39:18'),(130,'mechanic1@gmail.com',68,17.493886547955412,78.40106535204458,'2026-08-29 13:39:22'),(131,'mechanic1@gmail.com',68,17.4938329907621,78.4011189092379,'2026-08-29 13:39:27'),(132,'mechanic1@gmail.com',68,17.493787467147786,78.40116443285221,'2026-08-29 13:39:31'),(133,'mechanic1@gmail.com',68,17.49374877207562,78.40120312792438,'2026-08-29 13:39:36'),(134,'mechanic1@gmail.com',68,17.493715881264276,78.40123601873572,'2026-08-29 13:39:40'),(135,'mechanic1@gmail.com',68,17.5062795,78.3886724,'2026-08-29 13:39:46'),(136,'chary@vt.mc.in',115,17.506317,78.38859240000001,'2026-09-02 14:21:08'),(137,'chary@vt.mc.in',115,17.506317,78.38859240000001,'2026-09-02 14:21:19'),(138,'chary@vt.mc.in',115,17.5044045,78.39050490000001,'2026-09-02 14:21:23'),(139,'chary@vt.mc.in',115,17.502778875,78.39213052500001,'2026-09-02 14:21:28'),(140,'chary@vt.mc.in',115,17.50139709375,78.39351230625002,'2026-09-02 14:21:32'),(141,'chary@vt.mc.in',115,17.5002225796875,78.39468682031251,'2026-09-02 14:21:37'),(142,'chary@vt.mc.in',115,17.499224242734375,78.39568515726563,'2026-09-02 14:21:41'),(143,'chary@vt.mc.in',115,17.498375656324217,78.39653374367579,'2026-09-02 14:21:46'),(144,'chary@vt.mc.in',115,17.506317,78.38859240000001,'2026-09-02 14:21:51'),(145,'chary@vt.mc.in',115,17.506317,78.38859240000001,'2026-09-02 14:21:56'),(146,'chary@vt.mc.in',115,17.5044045,78.39050490000001,'2026-09-02 14:22:00'),(147,'chary@vt.mc.in',115,17.502778875,78.39213052500001,'2026-09-02 14:22:05'),(148,'chary@vt.mc.in',115,17.50139709375,78.39351230625002,'2026-09-02 14:22:09'),(149,'chary@vt.mc.in',115,17.5002225796875,78.39468682031251,'2026-09-02 14:22:14'),(150,'mechanic1@gmail.com',111,17.3700856,78.4481955,'2026-09-02 14:22:55'),(151,'mechanic1@gmail.com',111,17.3700856,78.4481955,'2026-09-02 14:23:12'),(152,'mechanic1@gmail.com',111,17.3700856,78.4481955,'2026-09-02 14:23:20'),(153,'mechanic@gmail.com',114,17.5063345,78.38866850000001,'2026-09-02 14:24:07'),(154,'mechanic@gmail.com',114,17.5063345,78.38866850000001,'2026-09-02 14:24:25'),(155,'mechanic2@gmail.com',113,17.5063394,78.38867880000001,'2026-09-02 14:24:49'),(156,'mechanic2@gmail.com',113,17.5063394,78.38867880000001,'2026-09-02 14:25:02'),(157,'mechanic2@gmail.com',113,17.504426900000002,78.39059130000001,'2026-09-02 14:25:07'),(158,'mechanic2@gmail.com',113,17.502801275000003,78.39221692500001,'2026-09-02 14:25:11'),(159,'chary@vt.mc.in',117,17.5063298,78.38833530000001,'2026-09-03 14:33:57'),(160,'chary@vt.mc.in',117,17.5063298,78.38833530000001,'2026-09-03 14:34:13'),(161,'chary@vt.mc.in',117,17.5044173,78.39024780000001,'2026-09-03 14:34:17'),(162,'chary@vt.mc.in',117,17.502791675,78.39187342500001,'2026-09-03 14:34:22'),(163,'chary@vt.mc.in',117,17.50140989375,78.39325520625002,'2026-09-03 14:34:26'),(164,'chary@vt.mc.in',117,17.5002353796875,78.39442972031252,'2026-09-03 14:34:31'),(165,'chary@vt.mc.in',117,17.499237042734375,78.39542805726563,'2026-09-03 14:34:35'),(166,'chary@vt.mc.in',117,17.498388456324218,78.39627664367579,'2026-09-03 14:34:40'),(167,'chary@vt.mc.in',117,17.497667157875586,78.39699794212443,'2026-09-03 14:34:44'),(168,'chary@vt.mc.in',117,17.497054054194248,78.39761104580576,'2026-09-03 14:34:49'),(169,'chary@vt.mc.in',117,17.49653291606511,78.39813218393489,'2026-09-03 14:34:53'),(170,'chary@vt.mc.in',117,17.5063298,78.38833530000001,'2026-09-03 14:35:00'),(171,'chary@vt.mc.in',117,17.5063298,78.38833530000001,'2026-09-03 14:35:05'),(172,'chary@vt.mc.in',117,17.5044173,78.39024780000001,'2026-09-03 14:35:10');
/*!40000 ALTER TABLE `mechanic_locations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mechanics`
--

DROP TABLE IF EXISTS `mechanics`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `mechanics` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `latitude` double DEFAULT NULL,
  `longitude` double DEFAULT NULL,
  `status` enum('available','busy','offline') DEFAULT 'available',
  `active_jobs` int DEFAULT '0',
  `last_seen` timestamp NULL DEFAULT NULL,
  `ratings_count` int DEFAULT '0',
  `average_rating` decimal(3,2) DEFAULT '0.00',
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `mechanics`
--

LOCK TABLES `mechanics` WRITE;
/*!40000 ALTER TABLE `mechanics` DISABLE KEYS */;
INSERT INTO `mechanics` VALUES (1,'raviteja','9876543210','mechanic@gmail.com',17.5063345,78.38866850000001,'available',0,'2026-09-02 14:24:25',0,0.00),(2,'manojkumar','9876543210','mechanic1@gmail.com',17.3700856,78.4481955,'available',0,'2026-09-02 14:23:20',0,0.00),(3,'venugopal','9876543210','mechanic2@gmail.com',17.502801275000003,78.39221692500001,'available',0,'2026-09-02 14:25:11',0,0.00),(4,'chary','0987654321','chary@vt.mc.in',17.5044173,78.39024780000001,'busy',0,'2026-09-03 14:35:10',0,0.00);
/*!40000 ALTER TABLE `mechanics` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_email` varchar(120) NOT NULL,
  `title` varchar(150) NOT NULL,
  `message` text NOT NULL,
  `read_status` tinyint(1) DEFAULT '0',
  `type` varchar(50) DEFAULT 'info',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=338 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (1,'24r11a66j3@gcet.edu.in','Booking Created','Your booking for refuel has been created successfully (ID: 31).',0,'booking','2026-08-12 05:55:11'),(2,'24r11a66j3@gcet.edu.in','Booking Created','Your booking for refuel has been created successfully (ID: 32).',0,'booking','2026-08-12 05:55:20'),(3,'test@gmail.com','Booking Created','Your booking for refuel has been created successfully (ID: 33).',0,'booking','2026-08-12 12:38:58'),(4,'test@gmail.com','Booking Created','Your booking for refuel has been created successfully (ID: 34).',0,'booking','2026-08-12 12:39:08'),(5,'mechanic@gmail.com','Job Reassigned','You have been assigned to Job ID 34 by Admin.',0,'booking','2026-08-12 12:40:31'),(6,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-12 12:40:31'),(7,'test@gmail.com','Booking Created','Your booking for refuel has been created successfully (ID: 35).',0,'booking','2026-08-14 13:02:43'),(8,'test@gmail.com','Payment Success','Payment verified for booking ID 35.',0,'payment','2026-08-14 13:03:14'),(9,'test@gmail.com','Booking Cancelled','Your booking ID 6 has been cancelled.',0,'booking','2026-08-14 13:03:34'),(10,'test@gmail.com','Booking Cancelled','Your booking ID 5 has been cancelled.',0,'booking','2026-08-14 13:03:37'),(11,'test@gmail.com','Booking Cancelled','Your booking ID 4 has been cancelled.',0,'booking','2026-08-14 13:03:41'),(12,'test@gmail.com','Booking Cancelled','Your booking ID 3 has been cancelled.',0,'booking','2026-08-14 13:03:44'),(13,'mechanic1@gmail.com','Job Reassigned','You have been assigned to Job ID 35 by Admin.',0,'booking','2026-08-14 13:11:45'),(14,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:11:45'),(15,'mechanic1@gmail.com','Job Reassigned','You have been assigned to Job ID 16 by Admin.',0,'booking','2026-08-14 13:12:28'),(16,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Assigned\' by Admin.',0,'booking','2026-08-14 13:12:28'),(17,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:29'),(18,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:30'),(19,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:32'),(20,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Completed\' by Admin.',0,'booking','2026-08-14 13:12:33'),(21,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:34'),(22,'test@gmail.com','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:35'),(23,'24r11a66j3@gcet.edu.in','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:36'),(24,'mechanic1@gmail.com','Job Reassigned','You have been assigned to Job ID 32 by Admin.',0,'booking','2026-08-14 13:12:48'),(25,'24r11a66j3@gcet.edu.in','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:48'),(26,'mechanic1@gmail.com','Job Reassigned','You have been assigned to Job ID 31 by Admin.',0,'booking','2026-08-14 13:12:51'),(27,'24r11a66j3@gcet.edu.in','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-08-14 13:12:51'),(28,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 36).',0,'booking','2026-08-29 13:10:30'),(29,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 36 for Test Customer.',0,'booking','2026-08-29 13:10:30'),(30,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-29 13:10:30'),(31,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 37).',0,'booking','2026-08-29 13:10:30'),(32,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 37 for Test Customer.',0,'booking','2026-08-29 13:10:30'),(33,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:10:30'),(34,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 38).',0,'booking','2026-08-29 13:10:38'),(35,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 38 for Test Customer.',0,'booking','2026-08-29 13:10:38'),(36,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-29 13:10:38'),(37,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 39).',0,'booking','2026-08-29 13:10:38'),(38,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 39 for Test Customer.',0,'booking','2026-08-29 13:10:38'),(39,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:10:38'),(40,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 40).',0,'booking','2026-08-29 13:10:38'),(41,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 40 for Test Customer.',0,'booking','2026-08-29 13:10:38'),(42,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:10:38'),(43,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 41).',0,'booking','2026-08-29 13:10:38'),(44,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 41 for Test Customer.',0,'booking','2026-08-29 13:10:38'),(45,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:10:38'),(46,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 42).',0,'booking','2026-08-29 13:10:39'),(47,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 42 for Test Customer.',0,'booking','2026-08-29 13:10:39'),(48,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:10:39'),(49,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 43).',0,'booking','2026-08-29 13:10:39'),(50,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 44).',0,'booking','2026-08-29 13:10:39'),(51,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 44 for Test Customer.',0,'booking','2026-08-29 13:10:39'),(52,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:10:39'),(53,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 44.',0,'booking','2026-08-29 13:10:39'),(54,'test_customer@gmail.com','Mechanic Reassigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:10:39'),(55,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 44) status is now: \'Assigned\'.',0,'booking','2026-08-29 13:10:39'),(56,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 44.',0,'booking','2026-08-29 13:10:39'),(57,'test_customer@gmail.com','Mechanic Reassigned','raviteja has been assigned to your request.',0,'booking','2026-08-29 13:10:39'),(58,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 44) status is now: \'Assigned\'.',0,'booking','2026-08-29 13:10:39'),(59,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 44) status is now: \'Pending\'.',0,'booking','2026-08-29 13:10:39'),(60,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 45).',0,'booking','2026-08-29 13:10:39'),(61,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 45 for Test Customer.',0,'booking','2026-08-29 13:10:39'),(62,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:10:39'),(63,'mechanic@gmail.com','Job Reassigned','You have been assigned to Job ID 45 by Admin.',0,'booking','2026-08-29 13:10:39'),(64,'test_customer@gmail.com','Booking Status Update','Your booking status has been updated to \'Assigned\' by Admin.',0,'booking','2026-08-29 13:10:39'),(65,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 46).',0,'booking','2026-08-29 13:10:39'),(66,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 46 for Test Customer.',0,'booking','2026-08-29 13:10:39'),(67,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:10:39'),(68,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 47).',0,'booking','2026-08-29 13:12:16'),(69,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 47 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(70,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(71,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 48).',0,'booking','2026-08-29 13:12:16'),(72,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 48 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(73,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(74,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 49).',0,'booking','2026-08-29 13:12:16'),(75,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 49 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(76,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(77,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 50).',0,'booking','2026-08-29 13:12:16'),(78,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 50 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(79,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(80,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 51).',0,'booking','2026-08-29 13:12:16'),(81,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 51 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(82,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(83,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 52).',0,'booking','2026-08-29 13:12:16'),(84,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 53).',0,'booking','2026-08-29 13:12:16'),(85,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 53 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(86,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(87,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 53.',0,'booking','2026-08-29 13:12:16'),(88,'test_customer@gmail.com','Mechanic Reassigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(89,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 53) status is now: \'Assigned\'.',0,'booking','2026-08-29 13:12:16'),(90,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 53.',0,'booking','2026-08-29 13:12:16'),(91,'test_customer@gmail.com','Mechanic Reassigned','raviteja has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(92,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 53) status is now: \'Assigned\'.',0,'booking','2026-08-29 13:12:16'),(93,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 53) status is now: \'Pending\'.',0,'booking','2026-08-29 13:12:16'),(94,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 54).',0,'booking','2026-08-29 13:12:16'),(95,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 54 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(96,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(97,'mechanic@gmail.com','Job Reassigned','You have been assigned to Job ID 54 by Admin.',0,'booking','2026-08-29 13:12:16'),(98,'test_customer@gmail.com','Booking Status Update','Your booking status has been updated to \'Assigned\' by Admin.',0,'booking','2026-08-29 13:12:16'),(99,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 55).',0,'booking','2026-08-29 13:12:16'),(100,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 55 for Test Customer.',0,'booking','2026-08-29 13:12:16'),(101,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:12:16'),(102,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 56).',0,'booking','2026-08-29 13:15:19'),(103,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 56 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(104,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(105,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 57).',0,'booking','2026-08-29 13:15:19'),(106,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 57 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(107,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(108,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 58).',0,'booking','2026-08-29 13:15:19'),(109,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 58 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(110,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(111,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 59).',0,'booking','2026-08-29 13:15:19'),(112,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 59 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(113,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(114,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 60).',0,'booking','2026-08-29 13:15:19'),(115,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 60 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(116,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(117,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 60.',0,'booking','2026-08-29 13:15:19'),(118,'test_customer@gmail.com','Mechanic Reassigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(119,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 60) status is now: \'Assigned\'.',0,'booking','2026-08-29 13:15:19'),(120,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 61).',0,'booking','2026-08-29 13:15:19'),(121,'test_customer@gmail.com','Subscription Activated','Your Car Wash Premium Subscription has been activated!',0,'subscription','2026-08-29 13:15:19'),(122,'test_customer@gmail.com','Payment Success','Payment verified for booking ID 62.',0,'payment','2026-08-29 13:15:19'),(123,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 64).',0,'booking','2026-08-29 13:15:19'),(124,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 64 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(125,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(126,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 65).',0,'booking','2026-08-29 13:15:19'),(127,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 65 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(128,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(129,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 65) status is now: \'Completed\'.',0,'booking','2026-08-29 13:15:19'),(130,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 66).',0,'booking','2026-08-29 13:15:19'),(131,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 66 for Test Customer.',0,'booking','2026-08-29 13:15:19'),(132,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-29 13:15:19'),(133,'luffy@gmail.com','Subscription Activated','Your Car Wash Premium Subscription has been activated!',0,'subscription','2026-08-29 13:24:43'),(134,'luffy@gmail.com','Payment Success','Payment verified for booking ID 67.',0,'payment','2026-08-29 13:24:43'),(135,'luffy@gmail.com','Booking Created','Your booking for refuel has been created successfully (ID: 68).',0,'booking','2026-08-29 13:25:59'),(136,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 68 for Luffy.',0,'booking','2026-08-29 13:25:59'),(137,'luffy@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-29 13:25:59'),(138,'luffy@gmail.com','Payment Success','Payment verified for booking ID 68.',0,'payment','2026-08-29 13:26:26'),(139,'luffy@gmail.com','Booking Status Update','Your service request (ID: 68) status is now: \'Accepted\'.',0,'booking','2026-08-29 13:36:05'),(140,'luffy@gmail.com','Booking Status Update','Your service request (ID: 68) status is now: \'On the way\'.',0,'booking','2026-08-29 13:36:10'),(141,'luffy@gmail.com','Booking Status Update','Your service request (ID: 68) status is now: \'Arrived\'.',0,'booking','2026-08-29 13:36:13'),(142,'luffy@gmail.com','Booking Status Update','Your service request (ID: 68) status is now: \'Started\'.',0,'booking','2026-08-29 13:36:20'),(143,'luffy@gmail.com','Booking Cancelled','Your booking ID 69 has been cancelled.',0,'booking','2026-08-29 13:40:54'),(144,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 70).',0,'booking','2026-08-31 08:13:04'),(145,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 70 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(146,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(147,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 71).',0,'booking','2026-08-31 08:13:04'),(148,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 71 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(149,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(150,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 72).',0,'booking','2026-08-31 08:13:04'),(151,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 72 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(152,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(153,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 73).',0,'booking','2026-08-31 08:13:04'),(154,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 73 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(155,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(156,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 74).',0,'booking','2026-08-31 08:13:04'),(157,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 74 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(158,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(159,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 74.',0,'booking','2026-08-31 08:13:04'),(160,'test_customer@gmail.com','Mechanic Reassigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(161,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 74) status is now: \'Assigned\'.',0,'booking','2026-08-31 08:13:04'),(162,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 75).',0,'booking','2026-08-31 08:13:04'),(163,'test_customer@gmail.com','Subscription Activated','Your Car Wash Premium Subscription has been activated!',0,'subscription','2026-08-31 08:13:04'),(164,'test_customer@gmail.com','Payment Success','Payment verified for booking ID 76.',0,'payment','2026-08-31 08:13:04'),(165,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 78).',0,'booking','2026-08-31 08:13:04'),(166,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 78 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(167,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(168,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 79).',0,'booking','2026-08-31 08:13:04'),(169,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 79 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(170,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(171,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 79) status is now: \'Completed\'.',0,'booking','2026-08-31 08:13:04'),(172,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 80).',0,'booking','2026-08-31 08:13:04'),(173,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 80 for Test Customer.',0,'booking','2026-08-31 08:13:04'),(174,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:13:04'),(175,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 81).',0,'booking','2026-08-31 08:14:33'),(176,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 81 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(177,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(178,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 82).',0,'booking','2026-08-31 08:14:33'),(179,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 82 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(180,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(181,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 83).',0,'booking','2026-08-31 08:14:33'),(182,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 83 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(183,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(184,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 84).',0,'booking','2026-08-31 08:14:33'),(185,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 84 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(186,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(187,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 85).',0,'booking','2026-08-31 08:14:33'),(188,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 85 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(189,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(190,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 85.',0,'booking','2026-08-31 08:14:33'),(191,'test_customer@gmail.com','Mechanic Reassigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(192,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 85) status is now: \'Assigned\'.',0,'booking','2026-08-31 08:14:33'),(193,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 86).',0,'booking','2026-08-31 08:14:33'),(194,'test_customer@gmail.com','Subscription Activated','Your Car Wash Premium Subscription has been activated!',0,'subscription','2026-08-31 08:14:33'),(195,'test_customer@gmail.com','Payment Success','Payment verified for booking ID 87.',0,'payment','2026-08-31 08:14:33'),(196,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 89).',0,'booking','2026-08-31 08:14:33'),(197,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 89 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(198,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(199,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 90).',0,'booking','2026-08-31 08:14:33'),(200,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 90 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(201,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(202,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 90) status is now: \'Completed\'.',0,'booking','2026-08-31 08:14:33'),(203,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 91).',0,'booking','2026-08-31 08:14:33'),(204,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 91 for Test Customer.',0,'booking','2026-08-31 08:14:33'),(205,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:14:33'),(206,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 92).',0,'booking','2026-08-31 08:15:13'),(207,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 92 for Test Customer.',0,'booking','2026-08-31 08:15:13'),(208,'test_customer@gmail.com','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-31 08:15:13'),(209,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 93).',0,'booking','2026-08-31 08:15:13'),(210,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 93 for Test Customer.',0,'booking','2026-08-31 08:15:13'),(211,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:15:13'),(212,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 94).',0,'booking','2026-08-31 08:15:13'),(213,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 94 for Test Customer.',0,'booking','2026-08-31 08:15:13'),(214,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:15:13'),(215,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 95).',0,'booking','2026-08-31 08:15:13'),(216,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 95 for Test Customer.',0,'booking','2026-08-31 08:15:13'),(217,'test_customer@gmail.com','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:15:13'),(218,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 96).',0,'booking','2026-08-31 08:15:13'),(219,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 96 for Test Customer.',0,'booking','2026-08-31 08:15:13'),(220,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:15:13'),(221,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 96.',0,'booking','2026-08-31 08:15:13'),(222,'test_customer@gmail.com','Mechanic Reassigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 08:15:13'),(223,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 96) status is now: \'Assigned\'.',0,'booking','2026-08-31 08:15:13'),(224,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 97).',0,'booking','2026-08-31 08:15:13'),(225,'test_customer@gmail.com','Subscription Activated','Your Car Wash Premium Subscription has been activated!',0,'subscription','2026-08-31 08:15:13'),(226,'test_customer@gmail.com','Payment Success','Payment verified for booking ID 98.',0,'payment','2026-08-31 08:15:13'),(227,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 100).',0,'booking','2026-08-31 08:15:13'),(228,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 100 for Test Customer.',0,'booking','2026-08-31 08:15:13'),(229,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:15:14'),(230,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 101).',0,'booking','2026-08-31 08:15:14'),(231,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 101 for Test Customer.',0,'booking','2026-08-31 08:15:14'),(232,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:15:14'),(233,'test_customer@gmail.com','Booking Status Update','Your service request (ID: 101) status is now: \'Completed\'.',0,'booking','2026-08-31 08:15:14'),(234,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 102).',0,'booking','2026-08-31 08:15:14'),(235,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 102 for Test Customer.',0,'booking','2026-08-31 08:15:14'),(236,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 08:15:14'),(237,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 103).',0,'booking','2026-08-31 09:36:39'),(238,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 103 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(239,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(240,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 104).',0,'booking','2026-08-31 09:36:39'),(241,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 104 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(242,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(243,'test_customer@gmail.com','Booking Created','Your booking for mechanic has been created successfully (ID: 105).',0,'booking','2026-08-31 09:36:39'),(244,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 105 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(245,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(246,'test_customer@gmail.com','Booking Created','Your booking for battery has been created successfully (ID: 106).',0,'booking','2026-08-31 09:36:39'),(247,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 106 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(248,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(249,'test_customer@gmail.com','Booking Created','Your booking for tire repair has been created successfully (ID: 107).',0,'booking','2026-08-31 09:36:39'),(250,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 107 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(251,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(252,'test_customer@gmail.com','Booking Created','Your booking for towing has been created successfully (ID: 108).',0,'booking','2026-08-31 09:36:39'),(253,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 108 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(254,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(255,'test_customer@gmail.com','Booking Created','Your booking for refuel has been created successfully (ID: 109).',0,'booking','2026-08-31 09:36:39'),(256,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 109 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(257,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(258,'test_customer@gmail.com','Booking Created','Your booking for refuel has been created successfully (ID: 110).',0,'booking','2026-08-31 09:36:39'),(259,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 110 for Test Customer.',0,'booking','2026-08-31 09:36:39'),(260,'test_customer@gmail.com','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 09:36:39'),(261,'ichi@bleach.anime.in','Booking Created','Your booking for mechanic has been created successfully (ID: 111).',0,'booking','2026-08-31 12:54:17'),(262,'mechanic1@gmail.com','New Service Request Assigned','You have been assigned to job ID 111 for ichigo kuraski.',0,'booking','2026-08-31 12:54:17'),(263,'ichi@bleach.anime.in','Mechanic Assigned','manojkumar has been assigned to your request.',0,'booking','2026-08-31 12:54:17'),(264,'ichi@bleach.anime.in','Subscription Activated','Your Car Wash Premium Subscription has been activated!',0,'subscription','2026-08-31 12:55:36'),(265,'ichi@bleach.anime.in','Payment Success','Payment verified for booking ID 112.',0,'payment','2026-08-31 12:55:36'),(266,'ichi@bleach.anime.in','Booking Created','Your booking for car wash has been created successfully (ID: 113).',0,'booking','2026-08-31 12:56:14'),(267,'mechanic2@gmail.com','New Service Request Assigned','You have been assigned to job ID 113 for ichigo kuraski.',0,'booking','2026-08-31 12:56:14'),(268,'ichi@bleach.anime.in','Mechanic Assigned','venugopal has been assigned to your request.',0,'booking','2026-08-31 12:56:14'),(269,'ichi@bleach.anime.in','Booking Created','Your booking for battery has been created successfully (ID: 114).',0,'booking','2026-08-31 12:56:40'),(270,'mechanic@gmail.com','New Service Request Assigned','You have been assigned to job ID 114 for ichigo kuraski.',0,'booking','2026-08-31 12:56:40'),(271,'ichi@bleach.anime.in','Mechanic Assigned','raviteja has been assigned to your request.',0,'booking','2026-08-31 12:56:40'),(272,'ichi@bleach.anime.in','Payment Success','Payment verified for booking ID 114.',0,'payment','2026-08-31 12:57:05'),(273,'ichi@bleach.anime.in','Booking Created','Your booking for tire repair has been created successfully (ID: 115).',0,'booking','2026-08-31 12:57:33'),(274,'ichi@bleach.anime.in','Payment Success','Payment verified for booking ID 115.',0,'payment','2026-08-31 12:58:01'),(275,'ichi@bleach.anime.in','Booking Created','Your booking for towing has been created successfully (ID: 116).',0,'booking','2026-08-31 12:58:32'),(276,'ichi@bleach.anime.in','Payment Success','Payment verified for booking ID 116.',0,'payment','2026-08-31 12:59:00'),(277,'ichi@bleach.anime.in','Booking Created','Your booking for refuel has been created successfully (ID: 117).',0,'booking','2026-09-02 14:15:45'),(278,'ichi@bleach.anime.in','Payment Success','Payment verified for booking ID 117.',0,'payment','2026-09-02 14:16:24'),(279,'chary@vt.mc.in','Job Reassigned','You have been assigned to Job ID 115 by Admin.',0,'booking','2026-09-02 14:20:21'),(280,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Pending\' by Admin.',0,'booking','2026-09-02 14:20:21'),(281,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Assigned\' by Admin.',0,'booking','2026-09-02 14:20:26'),(282,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 115) status is now: \'Accepted\'.',0,'booking','2026-09-02 14:21:10'),(283,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 115) status is now: \'On the way\'.',0,'booking','2026-09-02 14:21:14'),(284,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 115) status is now: \'Arrived\'.',0,'booking','2026-09-02 14:21:47'),(285,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 115) status is now: \'Started\'.',0,'booking','2026-09-02 14:21:51'),(286,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 111) status is now: \'Accepted\'.',0,'booking','2026-09-02 14:22:58'),(287,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 111) status is now: \'On the way\'.',0,'booking','2026-09-02 14:23:00'),(288,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 111) status is now: \'Arrived\'.',0,'booking','2026-09-02 14:23:03'),(289,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 111) status is now: \'Started\'.',0,'booking','2026-09-02 14:23:08'),(290,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 114) status is now: \'Accepted\'.',0,'booking','2026-09-02 14:24:11'),(291,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 114) status is now: \'On the way\'.',0,'booking','2026-09-02 14:24:15'),(292,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 114) status is now: \'Arrived\'.',0,'booking','2026-09-02 14:24:18'),(293,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 114) status is now: \'Started\'.',0,'booking','2026-09-02 14:24:21'),(294,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 113) status is now: \'Accepted\'.',0,'booking','2026-09-02 14:24:50'),(295,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 113) status is now: \'On the way\'.',0,'booking','2026-09-02 14:24:52'),(296,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 113) status is now: \'Arrived\'.',0,'booking','2026-09-02 14:24:56'),(297,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 113) status is now: \'Started\'.',0,'booking','2026-09-02 14:24:58'),(298,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Completed\' by Admin.',0,'booking','2026-09-02 14:26:10'),(299,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Completed\' by Admin.',0,'booking','2026-09-02 14:26:12'),(300,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Started\' by Admin.',0,'booking','2026-09-02 14:26:13'),(301,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Started\' by Admin.',0,'booking','2026-09-02 14:26:14'),(302,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Started\' by Admin.',0,'booking','2026-09-02 14:26:15'),(303,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Completed\' by Admin.',0,'booking','2026-09-02 14:27:55'),(304,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Completed\' by Admin.',0,'booking','2026-09-02 14:27:59'),(305,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Completed\' by Admin.',0,'booking','2026-09-02 14:28:04'),(306,'chary@vt.mc.in','Job Reassigned','You have been assigned to Job ID 117 by Admin.',0,'booking','2026-09-02 14:28:26'),(307,'ichi@bleach.anime.in','Booking Status Update','Your booking status has been updated to \'Assigned\' by Admin.',0,'booking','2026-09-02 14:28:26'),(308,'24r11a66j3@gcet.edu.in','Booking Created','Your booking for mechanic has been created successfully (ID: 118).',0,'booking','2026-09-03 12:57:38'),(309,'24r11a66j3@gcet.edu.in','Booking Created','Your booking for mechanic has been created successfully (ID: 119).',0,'booking','2026-09-03 12:58:17'),(310,'24r11a66j3@gcet.edu.in','Booking Created','Your booking for mechanic has been created successfully (ID: 120).',0,'booking','2026-09-03 14:25:01'),(311,'24r11a66j3@gcet.edu.in','Booking Status Update','Your service request (ID: 120) status is now: \'Inspecting\'.',0,'booking','2026-09-03 14:25:01'),(312,'24r11a66j3@gcet.edu.in','New Service Estimate','Your mechanic has inspected your vehicle and submitted an estimate of ₹2900.00 (Quote #1). Please review and approve.',0,'quote','2026-09-03 14:25:01'),(313,'mechanic@gmail.com','Quote Sent','Quotation #1 for ₹2900.00 was sent to customer successfully.',0,'quote','2026-09-03 14:25:01'),(314,'mechanic@gmail.com','Quotation Approved','Customer approved Quote #1 for ₹2900.00. Payment is pending.',0,'quote','2026-09-03 14:25:01'),(315,'24r11a66j3@gcet.edu.in','Quote Approved','You approved quotation #1 for ₹2900.00. Please proceed with payment.',0,'quote','2026-09-03 14:25:01'),(316,'24r11a66j3@gcet.edu.in','Payment Successful','Your payment of ₹2900.00 for booking #120 was verified successfully.',0,'payment','2026-09-03 14:25:01'),(317,'mechanic@gmail.com','Payment Received','Customer approved and paid ₹2900.00 for Job #120. You may now proceed with the service.',0,'payment','2026-09-03 14:25:01'),(318,'24r11a66j3@gcet.edu.in','Booking Created','Your booking for mechanic has been created successfully (ID: 121).',0,'booking','2026-09-03 14:29:55'),(319,'24r11a66j3@gcet.edu.in','Booking Status Update','Your service request (ID: 121) status is now: \'Inspecting\'.',0,'booking','2026-09-03 14:29:55'),(320,'24r11a66j3@gcet.edu.in','New Service Estimate','Your mechanic has inspected your vehicle and submitted an estimate of ₹2900.00 (Quote #2). Please review and approve.',0,'quote','2026-09-03 14:29:55'),(321,'mechanic@gmail.com','Quote Sent','Quotation #2 for ₹2900.00 was sent to customer successfully.',0,'quote','2026-09-03 14:29:55'),(322,'mechanic@gmail.com','Quotation Approved','Customer approved Quote #2 for ₹2900.00. Payment is pending.',0,'quote','2026-09-03 14:29:55'),(323,'24r11a66j3@gcet.edu.in','Quote Approved','You approved quotation #2 for ₹2900.00. Please proceed with payment.',0,'quote','2026-09-03 14:29:55'),(324,'24r11a66j3@gcet.edu.in','Payment Successful','Your payment of ₹2900.00 for booking #121 was verified successfully.',0,'payment','2026-09-03 14:29:56'),(325,'mechanic@gmail.com','Payment Received','Customer approved and paid ₹2900.00 for Job #121. You may now proceed with the service.',0,'payment','2026-09-03 14:29:56'),(326,'24r11a66j3@gcet.edu.in','Booking Status Update','Your service request (ID: 121) status is now: \'Completed\'.',0,'booking','2026-09-03 14:29:56'),(327,'ichi@bleach.anime.in','Booking Created','Your booking for mechanic has been created successfully (ID: 122).',0,'booking','2026-09-03 14:32:12'),(328,'24r11a66j3@gcet.edu.in','Booking Status Update','Your booking status has been updated to \'Assigned\' by Admin.',0,'booking','2026-09-03 14:33:05'),(329,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 117) status is now: \'Accepted\'.',0,'booking','2026-09-03 14:33:59'),(330,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 117) status is now: \'On the way\'.',0,'booking','2026-09-03 14:34:03'),(331,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 117) status is now: \'Arrived\'.',0,'booking','2026-09-03 14:34:05'),(332,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 117) status is now: \'Inspecting\'.',0,'booking','2026-09-03 14:34:08'),(333,'ichi@bleach.anime.in','New Service Estimate','Your mechanic has inspected your vehicle and submitted an estimate of ₹4400.00 (Quote #3). Please review and approve.',0,'quote','2026-09-03 14:34:56'),(334,'chary@vt.mc.in','Quote Sent','Quotation #3 for ₹4400.00 was sent to customer successfully.',0,'quote','2026-09-03 14:34:56'),(335,'ichi@bleach.anime.in','Booking Status Update','Your service request (ID: 117) status is now: \'Started\'.',0,'booking','2026-09-03 14:35:01'),(336,'ichi@bleach.anime.in','Payment Successful','Your payment of ₹4400.00 for booking #117 was verified successfully.',0,'payment','2026-09-03 14:35:58'),(337,'chary@vt.mc.in','Payment Received','Customer approved and paid ₹4400.00 for Job #117. You may now proceed with the service.',0,'payment','2026-09-03 14:35:58');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `patitents`
--

DROP TABLE IF EXISTS `patitents`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `patitents` (
  `p_id` int DEFAULT NULL,
  `p_name` varchar(30) DEFAULT NULL,
  `admit_date` date DEFAULT NULL,
  `discharge_date` date DEFAULT NULL,
  `doctor_name` varchar(30) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `patitents`
--

LOCK TABLES `patitents` WRITE;
/*!40000 ALTER TABLE `patitents` DISABLE KEYS */;
/*!40000 ALTER TABLE `patitents` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `quote_id` int DEFAULT NULL,
  `customer_email` varchar(120) DEFAULT NULL,
  `razorpay_order_id` varchar(100) NOT NULL,
  `razorpay_payment_id` varchar(100) DEFAULT NULL,
  `razorpay_signature` varchar(255) DEFAULT NULL,
  `amount` decimal(10,2) NOT NULL,
  `currency` varchar(10) DEFAULT 'INR',
  `status` varchar(50) DEFAULT 'pending',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `booking_id` (`booking_id`),
  KEY `fk_payments_quote` (`quote_id`),
  KEY `idx_razorpay_payment_id` (`razorpay_payment_id`),
  CONSTRAINT `fk_payments_quote` FOREIGN KEY (`quote_id`) REFERENCES `quotations` (`id`) ON DELETE SET NULL,
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (5,112,NULL,NULL,'order_TWNsyIU4LcZvGI','pay_TWNt7IO9GuYU7L','fa9e528ea98a7cb9b966ca3c28a4f7ba9a1b4fb5d2217ab154d6195e91b89f39',1299.00,'INR','paid','2026-08-31 12:55:12'),(6,114,NULL,NULL,'order_TWNuZK0wucOfH6','pay_TWNufuJZ2CHbmy','f3d9802d7442a0e259cb043ea4196fefe2540c6957f5d8034ee6e422e9240571',399.00,'INR','paid','2026-08-31 12:56:43'),(7,115,NULL,NULL,'order_TWNvWZO1Jip2PF','pay_TWNvgTFNFH5osp','e9f224a12f15767acd0aae1fcf90dce61763167a4ac40333fbbc8de4300ad9e3',149.00,'INR','paid','2026-08-31 12:57:37'),(8,116,NULL,NULL,'order_TWNwXIn8rkQeJF','pay_TWNwcn27zgX3iW','d8fdf584a00f241dbe53ff491182a3c2eac681ce9b1ed244b4e575102fbd0858',999.00,'INR','paid','2026-08-31 12:58:34'),(9,117,NULL,NULL,'order_TXCKKQIMUdiWf9','pay_TXCKe8QEppGpn0','281b927db1c900d588f13eedab587e5f5cad1d8b0ec664356eb90c5dcfa00589',1900.00,'INR','paid','2026-09-02 14:15:48'),(10,120,1,'24r11a66j3@gcet.edu.in','order_TXb1C8MtQvp14U','pay_test_1788445501','6b8a05edd0444170c6643acaec58576df2e5cbfcedbf649ae521f64d3069d793',2900.00,'INR','paid','2026-09-03 14:25:01'),(11,121,2,'24r11a66j3@gcet.edu.in','order_TXb6NlVsRC3kr5','pay_test_1788445796','c29373a0d00f6f9e7b3ef97d4ee2cf324defb5c630149837684db65b1963b656',2900.00,'INR','paid','2026-09-03 14:29:56'),(12,117,3,'ichi@bleach.anime.in','order_TXbCHU8xfbgBo6','pay_TXbCRlF7KCXMMV','7d4259facb3ba74c4164bfbcbe00a1270ae91d2053731547e7b3aafd96e7d671',4400.00,'INR','paid','2026-09-03 14:35:31');
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `quotation_items`
--

DROP TABLE IF EXISTS `quotation_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quotation_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `quote_id` int NOT NULL,
  `description` varchar(255) NOT NULL,
  `category` varchar(50) NOT NULL DEFAULT 'parts',
  `quantity` decimal(8,2) NOT NULL DEFAULT '1.00',
  `unit_price` decimal(10,2) NOT NULL DEFAULT '0.00',
  `total` decimal(10,2) NOT NULL DEFAULT '0.00',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `quote_id` (`quote_id`),
  CONSTRAINT `quotation_items_ibfk_1` FOREIGN KEY (`quote_id`) REFERENCES `quotations` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `quotation_items`
--

LOCK TABLES `quotation_items` WRITE;
/*!40000 ALTER TABLE `quotation_items` DISABLE KEYS */;
INSERT INTO `quotation_items` VALUES (1,1,'Battery replacement','parts',1.00,2500.00,2500.00,'2026-09-03 14:25:01'),(2,1,'Labour charges','labour',1.00,300.00,300.00,'2026-09-03 14:25:01'),(3,1,'Diagnostic inspection','inspection',1.00,100.00,100.00,'2026-09-03 14:25:01'),(4,2,'Battery replacement','parts',1.00,2500.00,2500.00,'2026-09-03 14:29:55'),(5,2,'Labour charges','labour',1.00,300.00,300.00,'2026-09-03 14:29:55'),(6,2,'Diagnostic inspection','inspection',1.00,100.00,100.00,'2026-09-03 14:29:55'),(7,3,'Battery replacement','parts',1.00,2500.00,2500.00,'2026-09-03 14:34:56'),(8,3,'Labour charges','labour',1.00,300.00,300.00,'2026-09-03 14:34:56'),(9,3,'Diagnostic inspection','inspection',1.00,100.00,100.00,'2026-09-03 14:34:56'),(10,3,'coolent','parts',1.00,1500.00,1500.00,'2026-09-03 14:34:56');
/*!40000 ALTER TABLE `quotation_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `quotations`
--

DROP TABLE IF EXISTS `quotations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quotations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `mechanic_email` varchar(120) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL DEFAULT '0.00',
  `labour_amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `parts_amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `inspection_amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `additional_amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `total_amount` decimal(10,2) NOT NULL,
  `currency` varchar(10) DEFAULT 'INR',
  `status` varchar(50) DEFAULT 'sent',
  `customer_notes` text,
  `mechanic_notes` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `approved_at` timestamp NULL DEFAULT NULL,
  `rejected_at` timestamp NULL DEFAULT NULL,
  `paid_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `booking_id` (`booking_id`),
  CONSTRAINT `quotations_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `quotations`
--

LOCK TABLES `quotations` WRITE;
/*!40000 ALTER TABLE `quotations` DISABLE KEYS */;
INSERT INTO `quotations` VALUES (1,120,'mechanic@gmail.com',2900.00,300.00,2500.00,100.00,0.00,2900.00,'INR','paid','','Tested alternator voltage and starter motor; battery cells dead.','2026-09-03 14:25:01','2026-09-03 14:25:01','2026-09-03 14:25:01',NULL,'2026-09-03 14:25:01'),(2,121,'mechanic@gmail.com',2900.00,300.00,2500.00,100.00,0.00,2900.00,'INR','paid','','Tested alternator voltage and starter motor; battery cells dead.','2026-09-03 14:29:55','2026-09-03 14:29:56','2026-09-03 14:29:55',NULL,'2026-09-03 14:29:56'),(3,117,'chary@vt.mc.in',4400.00,300.00,4000.00,100.00,0.00,4400.00,'INR','paid','','','2026-09-03 14:34:56','2026-09-03 14:35:58',NULL,NULL,'2026-09-03 14:35:58');
/*!40000 ALTER TABLE `quotations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reviews`
--

DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `customer_email` varchar(120) NOT NULL,
  `mechanic_email` varchar(120) DEFAULT NULL,
  `rating` int NOT NULL,
  `comment` text,
  `image_path` varchar(255) DEFAULT NULL,
  `status` varchar(50) DEFAULT 'approved',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `booking_id` (`booking_id`),
  CONSTRAINT `reviews_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`) ON DELETE CASCADE,
  CONSTRAINT `reviews_chk_1` CHECK (((`rating` >= 1) and (`rating` <= 5)))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reviews`
--

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
INSERT INTO `reviews` VALUES (1,112,'ichi@bleach.anime.in','',5,'good','','approved','2026-09-02 14:27:08');
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service_packages`
--

DROP TABLE IF EXISTS `service_packages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service_packages` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `service_type` varchar(50) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `description` text,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service_packages`
--

LOCK TABLES `service_packages` WRITE;
/*!40000 ALTER TABLE `service_packages` DISABLE KEYS */;
INSERT INTO `service_packages` VALUES (1,'Mechanic Assistance','mechanic',299.00,'Roadside mechanic help / diagnostic'),(2,'Emergency Petrol (5L)','refuel',525.00,'5 Litres of petrol delivered to your location'),(3,'Emergency Diesel (5L)','refuel',475.00,'5 Litres of diesel delivered to your location'),(4,'One Time Car Wash','car_wash',199.00,'Single professional car wash service'),(5,'Car Wash Weekly Subscription','car_wash',699.00,'4 washes in a month (1 per week)'),(6,'Car Wash Monthly Subscription','car_wash',1299.00,'8 washes in a month (2 per week)'),(7,'Battery Jump Start','battery',399.00,'Quick battery jump start services'),(8,'Tire Puncture Repair','tire_repair',149.00,'On-site tire puncture repair service'),(9,'Flatbed Towing','towing',999.00,'Professional flatbed vehicle towing service');
/*!40000 ALTER TABLE `service_packages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `subscriptions`
--

DROP TABLE IF EXISTS `subscriptions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `subscriptions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_email` varchar(120) NOT NULL,
  `plan_name` varchar(50) NOT NULL,
  `billing_period` varchar(50) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `status` varchar(50) DEFAULT 'active',
  `starts_at` date NOT NULL,
  `ends_at` date NOT NULL,
  `remaining_washes` int DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `subscriptions`
--

LOCK TABLES `subscriptions` WRITE;
/*!40000 ALTER TABLE `subscriptions` DISABLE KEYS */;
INSERT INTO `subscriptions` VALUES (10,'ichi@bleach.anime.in','Premium','monthly',1299.00,'active','2026-08-31','2026-09-30',7,'2026-08-31 12:55:36');
/*!40000 ALTER TABLE `subscriptions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('customer','mechanic','admin') NOT NULL DEFAULT 'customer',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'manne jayanth','24r11a66j3@gcet.edu.in','$2b$12$UyUE5RMunv5l1BoUhUL4ce/vLYtTQEeFTtLvzAuLQowTztjO6IGIO','customer','2026-03-29 14:08:03'),(2,'Admin User','admin@gmail.com','$2b$12$LkqhU6qzxDg1b2WnoAYj2uPo8Q3.faVdvmRLvciNyYoSvF.pBKRJC','admin','2026-03-29 14:58:46'),(4,'Jayanth','test@gmail.com','$2b$12$ozzp60kb0CZgg.hJAgrp/eW0gFvTTUjH.Y.zCtYX20u3Y5Y81QIRS','customer','2026-04-03 11:44:23'),(5,'raviteja','mechanic@gmail.com','$2b$12$w4jqwAOzDJQCjXRcZ7FYJ.HeCpyvrsKt4HnztjLVBW0RSXUksf/Tu','mechanic','2026-04-03 13:10:17'),(6,'manojkumar','mechanic1@gmail.com','$2b$12$4QLAeBRbpzp8WUtTkMXtNOHubRY7RIv8UZhLAtfqeWjIe1/Upzft.','mechanic','2026-04-03 13:10:49'),(9,'venugopal','mechanic2@gmail.com','$2b$12$jyVm4btbwcIUx8B9oDyGUObR5kbW8042JAZyogkcxmlbFOHK8t8.W','mechanic','2026-04-03 13:12:11'),(10,'abhiram','24r11a0573@gcet.edu.in','$2b$12$S7WrP7bnW3qxwZe68F1Gkuq9.KR/zmMlWAz6ky93AzdCU9CDNaZP2','customer','2026-04-09 08:18:54'),(11,'mannejayanth','mannejayanth7@gcet.edu.in','$2b$12$F/u.jH3a7.TyIn.nbOj0Vu0M51PzSK3tvOuacfLpwWIPymSekjOcq','customer','2026-07-26 06:28:00'),(12,'Jayanth Chowdary Manne','mannejayanth7@gmail.com','$2b$12$z26SvVUdxfs0KksFBmeyuOUSMa.4HfI9wTThR0zhIxCx.qBFndPJa','customer','2026-08-29 13:19:02'),(13,'Luffy','luffy@gmail.com','$2b$12$pV4mjuVG2AkSQGxNSnNkY.msPaJq1iQqxhzeVNZso/IntjOpSopsS','customer','2026-08-29 13:20:52'),(14,'ichigo kuraski','ichi@bleach.anime.in','$2b$12$DgB9NGDJWWpivrpgNzo6ZeXezjxUGJOVMdsaioIK1ScT3mLQ28oKC','customer','2026-08-31 12:52:41'),(15,'chary','chary@vt.mc.in','$2b$12$SJyvsmfrS0MtY4T4ZXcauu7iRngeHjTMqK9vS307Pvx3nsDAYrL1O','mechanic','2026-09-02 14:19:02');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `vehicles`
--

DROP TABLE IF EXISTS `vehicles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vehicles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_email` varchar(120) NOT NULL,
  `make` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  `year` int NOT NULL,
  `license_plate` varchar(50) NOT NULL,
  `type` varchar(50) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `vehicles`
--

LOCK TABLES `vehicles` WRITE;
/*!40000 ALTER TABLE `vehicles` DISABLE KEYS */;
INSERT INTO `vehicles` VALUES (1,'24r11a66j3@gcet.edu.in','tata','safari',2022,'ts 08 mn 8009','Car','2026-08-12 05:54:12'),(2,'test@gmail.com','tata','safari',2022,'ts 08 mn 8009','Car','2026-08-12 12:38:11'),(16,'luffy@gmail.com','BMW','m5 cs',2024,'TS 07  MF 1999','Car','2026-08-29 13:23:27'),(55,'test_customer@gmail.com','Honda','Civic',2020,'TS 09 EA 1234','Car','2026-08-31 08:15:14'),(56,'ichi@bleach.anime.in','Audi','Q7',1999,'TS 08 UG 2002','Car','2026-08-31 12:53:59');
/*!40000 ALTER TABLE `vehicles` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-09-03 23:04:31
