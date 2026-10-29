-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Oct 21, 2026 at 05:46 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `wash2go_latest`
--

-- --------------------------------------------------------

--
-- Table structure for table `bookings`
--

CREATE TABLE `bookings` (
  `id` int(11) NOT NULL,
  `customer_id` int(11) NOT NULL,
  `vehicle_id` int(11) NOT NULL,
  `service_id` int(11) NOT NULL,
  `washer_id` int(11) DEFAULT NULL,
  `lga_id` int(11) NOT NULL,
  `address` varchar(255) NOT NULL,
  `scheduled_at` datetime NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `status` enum('pending','assigned','accepted','arrived','in_progress','completed','cancelled') NOT NULL DEFAULT 'pending',
  `notes` varchar(500) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `arrived_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `bookings`
--

INSERT INTO `bookings` (`id`, `customer_id`, `vehicle_id`, `service_id`, `washer_id`, `lga_id`, `address`, `scheduled_at`, `price`, `status`, `notes`, `created_at`, `updated_at`, `arrived_at`) VALUES
(1, 2, 1, 1, NULL, 4, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-11-20 00:20:00', 3000.00, 'pending', NULL, '2026-10-15 07:16:10', '2026-10-15 07:16:10', NULL),
(2, 6, 2, 1, NULL, 9, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-11-12 11:30:00', 3000.00, 'cancelled', NULL, '2026-10-16 22:41:26', '2026-10-17 00:18:32', NULL),
(3, 6, 2, 3, 2, 513, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2027-12-01 12:12:00', 6500.00, 'in_progress', NULL, '2026-10-17 00:21:20', '2026-10-17 00:22:14', NULL),
(4, 9, 3, 4, 3, 514, 'ikorodu garage', '2026-12-22 00:12:00', 15000.00, 'completed', NULL, '2026-10-17 02:36:10', '2026-10-17 18:45:27', NULL),
(5, 9, 3, 3, 3, 514, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-12-12 12:12:00', 6500.00, 'cancelled', NULL, '2026-10-17 18:43:49', '2026-10-17 18:58:11', NULL),
(6, 9, 3, 2, NULL, 514, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-12-02 12:12:00', 4000.00, 'cancelled', NULL, '2026-10-17 18:55:29', '2026-10-17 18:58:04', NULL),
(7, 9, 3, 1, 3, 514, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-12-22 12:12:00', 3000.00, 'in_progress', NULL, '2026-10-17 18:58:50', '2026-10-17 19:12:01', NULL),
(8, 9, 3, 1, 3, 514, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-12-12 12:12:00', 3000.00, 'accepted', NULL, '2026-10-17 19:01:12', '2026-10-17 19:10:06', NULL),
(9, 9, 3, 1, NULL, 514, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-12-12 12:12:00', 3000.00, 'cancelled', NULL, '2026-10-17 19:08:26', '2026-10-17 19:12:54', NULL),
(10, 10, 4, 2, NULL, 514, '8, gdgdgwu getsta', '2026-12-14 23:02:00', 4000.00, 'cancelled', NULL, '2026-10-18 09:31:24', '2026-10-18 10:58:14', NULL),
(11, 10, 4, 1, NULL, 514, '8  Stephen Adetayo Street, Iju Obawole, Guru Maraji', '2026-12-22 22:30:00', 3000.00, 'cancelled', NULL, '2026-10-18 11:01:00', '2026-10-18 11:12:36', NULL),
(12, 10, 4, 2, NULL, 514, '7, odogunyan ikorodu lagos', '2026-12-23 00:12:00', 4000.00, 'cancelled', 'good washing please', '2026-10-18 11:34:59', '2026-10-18 12:44:14', NULL),
(13, 10, 4, 2, 3, 514, '7, odogunyan ikorodu lagos', '2026-12-23 00:12:00', 4000.00, 'cancelled', 'good washing please', '2026-10-18 11:35:00', '2026-10-18 12:44:11', NULL),
(14, 10, 4, 1, NULL, 514, '7, odogunyan ikorodu lagos', '2026-12-30 12:12:00', 3000.00, 'cancelled', NULL, '2026-10-18 12:42:25', '2026-10-18 12:43:09', NULL),
(15, 10, 4, 2, 3, 514, '7, odogunyan ikorodu lagos', '2026-12-31 10:12:00', 4000.00, 'accepted', NULL, '2026-10-18 13:00:35', '2026-10-18 13:01:29', NULL),
(16, 6, 2, 3, NULL, 514, '7, odogunyan ikorodu lagos', '2027-02-21 12:12:00', 6500.00, 'pending', NULL, '2026-10-18 18:30:47', '2026-10-18 18:30:47', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `booking_settlements`
--

CREATE TABLE `booking_settlements` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) NOT NULL,
  `payment_id` int(11) NOT NULL,
  `gross_amount` decimal(10,2) NOT NULL,
  `commission_percent` decimal(5,2) NOT NULL,
  `commission_amount` decimal(10,2) NOT NULL,
  `washer_earnings` decimal(10,2) NOT NULL,
  `callout_fee_paid` decimal(10,2) NOT NULL DEFAULT 0.00,
  `refunded_amount` decimal(10,2) NOT NULL DEFAULT 0.00,
  `washer_earnings_reversed_amount` decimal(10,2) NOT NULL DEFAULT 0.00,
  `commission_reversed_amount` decimal(10,2) NOT NULL DEFAULT 0.00,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ;

--
-- Dumping data for table `booking_settlements`
--

INSERT INTO `booking_settlements` (`id`, `booking_id`, `payment_id`, `gross_amount`, `commission_percent`, `commission_amount`, `washer_earnings`, `callout_fee_paid`, `refunded_amount`, `washer_earnings_reversed_amount`, `commission_reversed_amount`, `created_at`) VALUES
(1, 13, 6, 4000.00, 15.00, 600.00, 3400.00, 0.00, 0.00, 0.00, 0.00, '2026-10-18 11:35:22'),
(2, 14, 7, 3000.00, 15.00, 450.00, 2550.00, 0.00, 0.00, 0.00, 0.00, '2026-10-18 12:42:49'),
(3, 15, 8, 4000.00, 15.00, 600.00, 3400.00, 0.00, 0.00, 0.00, 0.00, '2026-10-18 13:00:46'),
(4, 16, 9, 6500.00, 15.00, 975.00, 5525.00, 0.00, 0.00, 0.00, 0.00, '2026-10-18 18:32:14');

-- --------------------------------------------------------

--
-- Table structure for table `commission_entries`
--

CREATE TABLE `commission_entries` (
  `id` int(11) NOT NULL,
  `settlement_id` int(11) NOT NULL,
  `event_key` varchar(120) NOT NULL,
  `entry_type` enum('earned','reversed') NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ;

--
-- Dumping data for table `commission_entries`
--

INSERT INTO `commission_entries` (`id`, `settlement_id`, `event_key`, `entry_type`, `amount`, `created_at`) VALUES
(1, 1, 'earned:6', 'earned', 600.00, '2026-10-18 11:35:22'),
(2, 2, 'earned:7', 'earned', 450.00, '2026-10-18 12:42:49'),
(3, 3, 'earned:8', 'earned', 600.00, '2026-10-18 13:00:46'),
(4, 4, 'earned:9', 'earned', 975.00, '2026-10-18 18:32:14');

-- --------------------------------------------------------

--
-- Table structure for table `lgas`
--

CREATE TABLE `lgas` (
  `id` int(11) NOT NULL,
  `state_id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `lgas`
--

INSERT INTO `lgas` (`id`, `state_id`, `name`) VALUES
(1, 1, 'Aba North'),
(2, 1, 'Aba South'),
(3, 1, 'Arochukwu'),
(4, 1, 'Bende'),
(5, 1, 'Ikwuano'),
(6, 1, 'Isiala-Ngwa North'),
(7, 1, 'Isiala-Ngwa South'),
(8, 1, 'Isikwuato'),
(9, 1, 'Nneochi'),
(10, 1, 'Obi-Ngwa'),
(11, 1, 'Ohafia'),
(12, 1, 'Osisioma'),
(13, 1, 'Ugwunagbo'),
(14, 1, 'Ukwa East'),
(15, 1, 'Ukwa West'),
(16, 1, 'Umuahia North'),
(17, 1, 'Umuahia South'),
(18, 2, 'Demsa'),
(19, 2, 'Fufore'),
(20, 2, 'Genye'),
(21, 2, 'Girei'),
(22, 2, 'Gombi'),
(23, 2, 'Guyuk'),
(24, 2, 'Hong'),
(25, 2, 'Jada'),
(26, 2, 'Jimeta'),
(27, 2, 'Lamurde'),
(28, 2, 'Madagali'),
(29, 2, 'Maiha'),
(30, 2, 'Mayo Belwa'),
(31, 2, 'Michika'),
(32, 2, 'Mubi North'),
(33, 2, 'Mubi South'),
(34, 2, 'Numan'),
(35, 2, 'Shelleng'),
(36, 2, 'Song'),
(37, 2, 'Toungo'),
(38, 2, 'Yola'),
(39, 3, 'Abak'),
(40, 3, 'Eastern-Obolo'),
(41, 3, 'Eket'),
(42, 3, 'Ekpe-Atani'),
(43, 3, 'Essien-Udim'),
(44, 3, 'Esit Ekit'),
(45, 3, 'Etim-Ekpo'),
(46, 3, 'Etinam'),
(47, 3, 'Ibeno'),
(48, 3, 'Ibesikp-Asitan'),
(49, 3, 'Ibiono-Ibom'),
(50, 3, 'Ika'),
(51, 3, 'Ikono'),
(52, 3, 'Ikot-Abasi'),
(53, 3, 'Ikot-Ekpene'),
(54, 3, 'Ini'),
(55, 3, 'Itu'),
(56, 3, 'Mbo'),
(57, 3, 'Mkpae-Enin'),
(58, 3, 'Nsit-Ibom'),
(59, 3, 'Nsit-Ubium'),
(60, 3, 'Obot-Akara'),
(61, 3, 'Okobo'),
(62, 3, 'Onna'),
(63, 3, 'Oron'),
(64, 3, 'Oro-Anam'),
(65, 3, 'Udung-Uko'),
(66, 3, 'Ukanefun'),
(67, 3, 'Uru Offong Oruko'),
(68, 3, 'Uruan'),
(69, 3, 'Uquo Ibene'),
(70, 3, 'Uyo'),
(71, 4, 'Aguata'),
(72, 4, 'Anambra'),
(73, 4, 'Anambra West'),
(74, 4, 'Anaocha'),
(75, 4, 'Awka- North'),
(76, 4, 'Awka-South'),
(77, 4, 'Ayamelum'),
(78, 4, 'Dunukofia'),
(79, 4, 'Ekwusigo'),
(80, 4, 'Idemili-North'),
(81, 4, 'Idemili-South'),
(82, 4, 'Ihiala'),
(83, 4, 'Njikoka'),
(84, 4, 'Nnewi-North'),
(85, 4, 'Nnewi-South'),
(86, 4, 'Ogbaru'),
(87, 4, 'Onitsha North'),
(88, 4, 'Onitsha South'),
(89, 4, 'Orumba North'),
(90, 4, 'Orumba South'),
(91, 4, 'Oyi'),
(92, 5, 'Alkaleri'),
(93, 5, 'Bauchi'),
(94, 5, 'Bogoro'),
(95, 5, 'Damban'),
(96, 5, 'Darazo'),
(97, 5, 'Dass'),
(98, 5, 'Gamawa'),
(99, 5, 'Ganjuwa'),
(100, 5, 'Giade'),
(101, 5, 'Itas/Gadau'),
(102, 5, 'Jama\'are'),
(103, 5, 'Katagum'),
(104, 5, 'Kirfi'),
(105, 5, 'Misau'),
(106, 5, 'Ningi'),
(107, 5, 'Shira'),
(108, 5, 'Tafawa-Balewa'),
(109, 5, 'Toro'),
(110, 5, 'Warji'),
(111, 5, 'Zaki'),
(112, 6, 'Brass'),
(113, 6, 'Ekeremor'),
(114, 6, 'Kolokuma/Opokuma'),
(115, 6, 'Nembe'),
(116, 6, 'Ogbia'),
(117, 6, 'Sagbama'),
(118, 6, 'Southern-Ijaw'),
(119, 6, 'Yenagoa'),
(120, 6, 'Kembe'),
(121, 7, 'Ado'),
(122, 7, 'Agatu'),
(123, 7, 'Apa'),
(124, 7, 'Buruku'),
(125, 7, 'Gboko'),
(126, 7, 'Guma'),
(127, 7, 'Gwer-East'),
(128, 7, 'Gwer-West'),
(129, 7, 'Katsina-Ala'),
(130, 7, 'Konshisha'),
(131, 7, 'Kwande'),
(132, 7, 'Logo'),
(133, 7, 'Makurdi'),
(134, 7, 'Obi'),
(135, 7, 'Ogbadibo'),
(136, 7, 'Ohimini'),
(137, 7, 'Oju'),
(138, 7, 'Okpokwu'),
(139, 7, 'Otukpo'),
(140, 7, 'Tarkar'),
(141, 7, 'Vandeikya'),
(142, 7, 'Ukum'),
(143, 7, 'Ushongo'),
(144, 8, 'Abadan'),
(145, 8, 'Askira-Uba'),
(146, 8, 'Bama'),
(147, 8, 'Bayo'),
(148, 8, 'Biu'),
(149, 8, 'Chibok'),
(150, 8, 'Damboa'),
(151, 8, 'Dikwa'),
(152, 8, 'Gubio'),
(153, 8, 'Guzamala'),
(154, 8, 'Gwoza'),
(155, 8, 'Hawul'),
(156, 8, 'Jere'),
(157, 8, 'Kaga'),
(158, 8, 'Kala/Balge'),
(159, 8, 'Kukawa'),
(160, 8, 'Konduga'),
(161, 8, 'Kwaya-Kusar'),
(162, 8, 'Mafa'),
(163, 8, 'Magumeri'),
(164, 8, 'Maiduguri'),
(165, 8, 'Marte'),
(166, 8, 'Mobbar'),
(167, 8, 'Monguno'),
(168, 8, 'Ngala'),
(169, 8, 'Nganzai'),
(170, 8, 'Shani'),
(171, 9, 'Abi'),
(172, 9, 'Akamkpa'),
(173, 9, 'Akpabuyo'),
(174, 9, 'Bakassi'),
(175, 9, 'Bekwara'),
(176, 9, 'Biasi'),
(177, 9, 'Boki'),
(178, 9, 'Calabar-Municipal'),
(179, 9, 'Calabar-South'),
(180, 9, 'Etunk'),
(181, 9, 'Ikom'),
(182, 9, 'Obantiku'),
(183, 9, 'Ogoja'),
(184, 9, 'Ugep North'),
(185, 9, 'Yakurr'),
(186, 9, 'Yala'),
(187, 10, 'Aniocha North'),
(188, 10, 'Aniocha South'),
(189, 10, 'Bomadi'),
(190, 10, 'Burutu'),
(191, 10, 'Ethiope East'),
(192, 10, 'Ethiope West'),
(193, 10, 'Ika North East'),
(194, 10, 'Ika South'),
(195, 10, 'Isoko North'),
(196, 10, 'Isoko South'),
(197, 10, 'Ndokwa East'),
(198, 10, 'Ndokwa West'),
(199, 10, 'Okpe'),
(200, 10, 'Oshimili North'),
(201, 10, 'Oshimili South'),
(202, 10, 'Patani'),
(203, 10, 'Sapele'),
(204, 10, 'Udu'),
(205, 10, 'Ughilli North'),
(206, 10, 'Ughilli South'),
(207, 10, 'Ukwuani'),
(208, 10, 'Uvwie'),
(209, 10, 'Warri Central'),
(210, 10, 'Warri North'),
(211, 10, 'Warri South'),
(212, 11, 'Abakaliki'),
(213, 11, 'Ofikpo North'),
(214, 11, 'Ofikpo South'),
(215, 11, 'Ebonyi'),
(216, 11, 'Ezza North'),
(217, 11, 'Ezza South'),
(218, 11, 'Ikwo'),
(219, 11, 'Ishielu'),
(220, 11, 'Ivo'),
(221, 11, 'Izzi'),
(222, 11, 'Ohaukwu'),
(223, 11, 'Ohaozara'),
(224, 11, 'Onicha'),
(225, 12, 'Akoko Edo'),
(226, 12, 'Egor'),
(227, 12, 'Esan Central'),
(228, 12, 'Esan North East'),
(229, 12, 'Esan South East'),
(230, 12, 'Esan West'),
(231, 12, 'Etsako-Central'),
(232, 12, 'Etsako-West'),
(233, 12, 'Igueben'),
(234, 12, 'Ikpoba-Okha'),
(235, 12, 'Oredo'),
(236, 12, 'Orhionmwon'),
(237, 12, 'Ovia North East'),
(238, 12, 'Ovia South West'),
(239, 12, 'Owan East'),
(240, 12, 'Owan West'),
(241, 12, 'Umunniwonde'),
(242, 13, 'Ado Ekiti'),
(243, 13, 'Aiyedire'),
(244, 13, 'Efon'),
(245, 13, 'Ekiti-East'),
(246, 13, 'Ekiti-South West'),
(247, 13, 'Ekiti West'),
(248, 13, 'Emure'),
(249, 13, 'Ido Osi'),
(250, 13, 'Ijero'),
(251, 13, 'Ikere'),
(252, 13, 'Ikole'),
(253, 13, 'Ilejemeta'),
(254, 13, 'Irepodun/Ifelodun'),
(255, 13, 'Ise Orun'),
(256, 13, 'Moba'),
(257, 13, 'Oye'),
(258, 14, 'Aninri'),
(259, 14, 'Awgu'),
(260, 14, 'Enugu East'),
(261, 14, 'Enugu North'),
(262, 14, 'Enugu South'),
(263, 14, 'Ezeagu'),
(264, 14, 'Igbo Etiti'),
(265, 14, 'Igbo Eze North'),
(266, 14, 'Igbo Eze South'),
(267, 14, 'Isi Uzo'),
(268, 14, 'Nkanu East'),
(269, 14, 'Nkanu West'),
(270, 14, 'Nsukka'),
(271, 14, 'Oji-River'),
(272, 14, 'Udenu'),
(273, 14, 'Udi'),
(274, 14, 'Uzo Uwani'),
(275, 15, 'Akko'),
(276, 15, 'Balanga'),
(277, 15, 'Billiri'),
(278, 15, 'Dukku'),
(279, 15, 'Funakaye'),
(280, 15, 'Gombe'),
(281, 15, 'Kaltungo'),
(282, 15, 'Kwami'),
(283, 15, 'Nafada/Bajoga'),
(284, 15, 'Shongom'),
(285, 15, 'Yamltu/Deba'),
(286, 16, 'Ahiazu-Mbaise'),
(287, 16, 'Ehime-Mbano'),
(288, 16, 'Ezinihtte'),
(289, 16, 'Ideato North'),
(290, 16, 'Ideato South'),
(291, 16, 'Ihitte/Uboma'),
(292, 16, 'Ikeduru'),
(293, 16, 'Isiala-Mbano'),
(294, 16, 'Isu'),
(295, 16, 'Mbaitoli'),
(296, 16, 'Ngor-Okpala'),
(297, 16, 'Njaba'),
(298, 16, 'Nkwerre'),
(299, 16, 'Nwangele'),
(300, 16, 'Obowo'),
(301, 16, 'Oguta'),
(302, 16, 'Ohaji-Eggema'),
(303, 16, 'Okigwe'),
(304, 16, 'Onuimo'),
(305, 16, 'Orlu'),
(306, 16, 'Orsu'),
(307, 16, 'Oru East'),
(308, 16, 'Oru West'),
(309, 16, 'Owerri Municipal'),
(310, 16, 'Owerri North'),
(311, 16, 'Owerri West'),
(312, 17, 'Auyu'),
(313, 17, 'Babura'),
(314, 17, 'Birnin Kudu'),
(315, 17, 'Birniwa'),
(316, 17, 'Bosuwa'),
(317, 17, 'Buji'),
(318, 17, 'Dutse'),
(319, 17, 'Gagarawa'),
(320, 17, 'Garki'),
(321, 17, 'Gumel'),
(322, 17, 'Guri'),
(323, 17, 'Gwaram'),
(324, 17, 'Gwiwa'),
(325, 17, 'Hadejia'),
(326, 17, 'Jahun'),
(327, 17, 'Kafin Hausa'),
(328, 17, 'Kaugama'),
(329, 17, 'Kazaure'),
(330, 17, 'Kirikasanuma'),
(331, 17, 'Kiyawa'),
(332, 17, 'Maigatari'),
(333, 17, 'Malam Maduri'),
(334, 17, 'Miga'),
(335, 17, 'Ringim'),
(336, 17, 'Roni'),
(337, 17, 'Sule Tankarkar'),
(338, 17, 'Taura'),
(339, 17, 'Yankwashi'),
(340, 18, 'Birnin-Gwari'),
(341, 18, 'Chikun'),
(342, 18, 'Giwa'),
(343, 18, 'Gwagwada'),
(344, 18, 'Igabi'),
(345, 18, 'Ikara'),
(346, 18, 'Jaba'),
(347, 18, 'Jema\'a'),
(348, 18, 'Kachia'),
(349, 18, 'Kaduna North'),
(350, 18, 'Kagarko'),
(351, 18, 'Kajuru'),
(352, 18, 'Kaura'),
(353, 18, 'Kauru'),
(354, 18, 'Koka/Kawo'),
(355, 18, 'Kubah'),
(356, 18, 'Kudan'),
(357, 18, 'Lere'),
(358, 18, 'Makarfi'),
(359, 18, 'Sabon Gari'),
(360, 18, 'Sanga'),
(361, 18, 'Sabo'),
(362, 18, 'Tudun-Wada/Makera'),
(363, 18, 'Zango-Kataf'),
(364, 18, 'Zaria'),
(365, 19, 'Ajingi'),
(366, 19, 'Albasu'),
(367, 19, 'Bagwai'),
(368, 19, 'Bebeji'),
(369, 19, 'Bichi'),
(370, 19, 'Bunkure'),
(371, 19, 'Dala'),
(372, 19, 'Dambatta'),
(373, 19, 'Dawakin Kudu'),
(374, 19, 'Dawakin Tofa'),
(375, 19, 'Doguwa'),
(376, 19, 'Fagge'),
(377, 19, 'Gabasawa'),
(378, 19, 'Garko'),
(379, 19, 'Garun-Mallam'),
(380, 19, 'Gaya'),
(381, 19, 'Gezawa'),
(382, 19, 'Gwale'),
(383, 19, 'Gwarzo'),
(384, 19, 'Kabo'),
(385, 19, 'Kano Municipal'),
(386, 19, 'Karaye'),
(387, 19, 'Kibiya'),
(388, 19, 'Kiru'),
(389, 19, 'Kumbotso'),
(390, 19, 'Kunchi'),
(391, 19, 'Kura'),
(392, 19, 'Madobi'),
(393, 19, 'Makoda'),
(394, 19, 'Minjibir'),
(395, 19, 'Nasarawa'),
(396, 19, 'Rano'),
(397, 19, 'Rimin Gado'),
(398, 19, 'Rogo'),
(399, 19, 'Shanono'),
(400, 19, 'Sumaila'),
(401, 19, 'Takai'),
(402, 19, 'Tarauni'),
(403, 19, 'Tofa'),
(404, 19, 'Tsanyawa'),
(405, 19, 'Tudun Wada'),
(406, 19, 'Ngogo'),
(407, 19, 'Warawa'),
(408, 19, 'Wudil'),
(409, 20, 'Bakori'),
(410, 20, 'Batagarawa'),
(411, 20, 'Batsari'),
(412, 20, 'Baure'),
(413, 20, 'Bindawa'),
(414, 20, 'Charanchi'),
(415, 20, 'Danja'),
(416, 20, 'Danjume'),
(417, 20, 'Dan-Musa'),
(418, 20, 'Daura'),
(419, 20, 'Dutsi'),
(420, 20, 'Dutsinma'),
(421, 20, 'Faskari'),
(422, 20, 'Funtua'),
(423, 20, 'Ingara'),
(424, 20, 'Jibia'),
(425, 20, 'Kafur'),
(426, 20, 'Kaita'),
(427, 20, 'Kankara'),
(428, 20, 'Kankia'),
(429, 20, 'Katsina'),
(430, 20, 'Kurfi'),
(431, 20, 'Kusada'),
(432, 20, 'Mai Adua'),
(433, 20, 'Malumfashi'),
(434, 20, 'Mani'),
(435, 20, 'Mashi'),
(436, 20, 'Matazu'),
(437, 20, 'Musawa'),
(438, 20, 'Rimi'),
(439, 20, 'Sabuwa'),
(440, 20, 'Safana'),
(441, 20, 'Sandamu'),
(442, 20, 'Zango'),
(443, 21, 'Aleira'),
(444, 21, 'Arewa'),
(445, 21, 'Argungu'),
(446, 21, 'Augie'),
(447, 21, 'Bagudo'),
(448, 21, 'Birnin-Kebbi'),
(449, 21, 'Bumza'),
(450, 21, 'Dandi'),
(451, 21, 'Danko'),
(452, 21, 'Fakai'),
(453, 21, 'Gwandu'),
(454, 21, 'Jega'),
(455, 21, 'Kalgo'),
(456, 21, 'Koko-Besse'),
(457, 21, 'Maiyama'),
(458, 21, 'Ngaski'),
(459, 21, 'Sakaba'),
(460, 21, 'Shanga'),
(461, 21, 'Suru'),
(462, 21, 'Wasagu'),
(463, 21, 'Yauri'),
(464, 21, 'Zuru'),
(465, 22, 'Adavi'),
(466, 22, 'Ajaokuta'),
(467, 22, 'Ankpa'),
(468, 22, 'Bassa'),
(469, 22, 'Dekina'),
(470, 22, 'Ibaji'),
(471, 22, 'Idah'),
(472, 22, 'Igalamela'),
(473, 22, 'Ijumu'),
(474, 22, 'Kabba/Bunu'),
(475, 22, 'Kogi'),
(476, 22, 'Lokoja'),
(477, 22, 'Mopa-Muro-Mopi'),
(478, 22, 'Ofu'),
(479, 22, 'Ogori/Magongo'),
(480, 22, 'Okehi'),
(481, 22, 'Okene'),
(482, 22, 'Olamaboro'),
(483, 22, 'Omala'),
(484, 22, 'Oyi'),
(485, 22, 'Yagba-East'),
(486, 22, 'Yagba-West'),
(487, 23, 'Asa'),
(488, 23, 'Baruten'),
(489, 23, 'Edu'),
(490, 23, 'Ekiti'),
(491, 23, 'Ifelodun'),
(492, 23, 'Ilorin East'),
(493, 23, 'Ilorin South'),
(494, 23, 'Ilorin West'),
(495, 23, 'Irepodun'),
(496, 23, 'Isin'),
(497, 23, 'Kaiama'),
(498, 23, 'Moro'),
(499, 23, 'Offa'),
(500, 23, 'Oke-Ero'),
(501, 23, 'Oyun'),
(502, 23, 'Pategi'),
(503, 24, 'Agege'),
(504, 24, 'Ajeromi-Ifelodun'),
(505, 24, 'Alimosho'),
(506, 24, 'Amuwo-Odofin'),
(507, 24, 'Apapa'),
(508, 24, 'Badagry'),
(509, 24, 'Epe'),
(510, 24, 'Eti-Osa'),
(511, 24, 'Ibeju-Lekki'),
(512, 24, 'Ifako-Ijaiye'),
(513, 24, 'Ikeja'),
(514, 24, 'Ikorodu'),
(515, 24, 'Kosofe'),
(516, 24, 'Lagos-Island'),
(517, 24, 'Lagos-Mainland'),
(518, 24, 'Mushin'),
(519, 24, 'Ojo'),
(520, 24, 'Oshodi-Isolo'),
(521, 24, 'Shomolu'),
(522, 24, 'Surulere'),
(523, 25, 'Akwanga'),
(524, 25, 'Awe'),
(525, 25, 'Doma'),
(526, 25, 'Karu'),
(527, 25, 'Keana'),
(528, 25, 'Keffi'),
(529, 25, 'Kokona'),
(530, 25, 'Lafia'),
(531, 25, 'Nassarawa'),
(532, 25, 'Nassarawa Eggor'),
(533, 25, 'Obi'),
(534, 25, 'Toto'),
(535, 25, 'Wamba'),
(536, 26, 'Agaie'),
(537, 26, 'Agwara'),
(538, 26, 'Bida'),
(539, 26, 'Borgu'),
(540, 26, 'Bosso'),
(541, 26, 'Chanchaga'),
(542, 26, 'Edati'),
(543, 26, 'Gbako'),
(544, 26, 'Gurara'),
(545, 26, 'Katcha'),
(546, 26, 'Kontagora'),
(547, 26, 'Lapai'),
(548, 26, 'Lavum'),
(549, 26, 'Magama'),
(550, 26, 'Mariga'),
(551, 26, 'Mashegu'),
(552, 26, 'Mokwa'),
(553, 26, 'Muya'),
(554, 26, 'Paikoro'),
(555, 26, 'Rafi'),
(556, 26, 'Rajau'),
(557, 26, 'Shiroro'),
(558, 26, 'Suleja'),
(559, 26, 'Tafa'),
(560, 26, 'Wushishi'),
(561, 27, 'Abeokuta -North'),
(562, 27, 'Abeokuta -South'),
(563, 27, 'Ado-Odu/Ota'),
(564, 27, 'Yewa-North'),
(565, 27, 'Yewa-South'),
(566, 27, 'Ewekoro'),
(567, 27, 'Ifo'),
(568, 27, 'Ijebu East'),
(569, 27, 'Ijebu North'),
(570, 27, 'Ijebu North-East'),
(571, 27, 'Ijebu-Ode'),
(572, 27, 'Ikenne'),
(573, 27, 'Imeko-Afon'),
(574, 27, 'Ipokia'),
(575, 27, 'Obafemi -Owode'),
(576, 27, 'Odeda'),
(577, 27, 'Odogbolu'),
(578, 27, 'Ogun-Water Side'),
(579, 27, 'Remo-North'),
(580, 27, 'Shagamu'),
(581, 28, 'Akoko-North-East'),
(582, 28, 'Akoko-North-West'),
(583, 28, 'Akoko-South-West'),
(584, 28, 'Akoko-South-East'),
(585, 28, 'Akure- South'),
(586, 28, 'Akure-North'),
(587, 28, 'Ese-Odo'),
(588, 28, 'Idanre'),
(589, 28, 'Ifedore'),
(590, 28, 'Ilaje'),
(591, 28, 'Ile-Oluji-Okeigbo'),
(592, 28, 'Irele'),
(593, 28, 'Odigbo'),
(594, 28, 'Okitipupa'),
(595, 28, 'Ondo-West'),
(596, 28, 'Ondo East'),
(597, 28, 'Ose'),
(598, 28, 'Owo'),
(599, 29, 'Atakumosa'),
(600, 29, 'Atakumosa East'),
(601, 29, 'Ayeda-Ade'),
(602, 29, 'Ayedire'),
(603, 29, 'Boluwaduro'),
(604, 29, 'Boripe'),
(605, 29, 'Ede'),
(606, 29, 'Ede North'),
(607, 29, 'Egbedore'),
(608, 29, 'Ejigbo'),
(609, 29, 'Ife'),
(610, 29, 'Ife East'),
(611, 29, 'Ife North'),
(612, 29, 'Ife South'),
(613, 29, 'Ifedayo'),
(614, 29, 'Ifelodun'),
(615, 29, 'Ila'),
(616, 29, 'Ilesha'),
(617, 29, 'Ilesha-West'),
(618, 29, 'Irepodun'),
(619, 29, 'Irewole'),
(620, 29, 'Isokun'),
(621, 29, 'Iwo'),
(622, 29, 'Obokun'),
(623, 29, 'Odo-Otin'),
(624, 29, 'Ola Oluwa'),
(625, 29, 'Olorunda'),
(626, 29, 'Ori-Ade'),
(627, 29, 'Orolu'),
(628, 29, 'Osogbo'),
(629, 30, 'Afijio'),
(630, 30, 'Akinyele'),
(631, 30, 'Atiba'),
(632, 30, 'Atisbo'),
(633, 30, 'Egbeda'),
(634, 30, 'Ibadan-Central'),
(635, 30, 'Ibadan-North-East'),
(636, 30, 'Ibadan-North-West'),
(637, 30, 'Ibadan-South-East'),
(638, 30, 'Ibadan-South West'),
(639, 30, 'Ibarapa-Central'),
(640, 30, 'Ibarapa-East'),
(641, 30, 'Ibarapa-North'),
(642, 30, 'Ido'),
(643, 30, 'Ifedayo'),
(644, 30, 'Ifeloju'),
(645, 30, 'Irepo'),
(646, 30, 'Iseyin'),
(647, 30, 'Itesiwaju'),
(648, 30, 'Iwajowa'),
(649, 30, 'Kajola'),
(650, 30, 'Lagelu'),
(651, 30, 'Odo-Oluwa'),
(652, 30, 'Ogbomoso-North'),
(653, 30, 'Ogbomosho-South'),
(654, 30, 'Olorunsogo'),
(655, 30, 'Oluyole'),
(656, 30, 'Ona-Ara'),
(657, 30, 'Orelope'),
(658, 30, 'Ori-Ire'),
(659, 30, 'Oyo East'),
(660, 30, 'Oyo West'),
(661, 30, 'Saki East'),
(662, 30, 'Saki West'),
(663, 30, 'Surulere'),
(664, 31, 'Barkin Ladi'),
(665, 31, 'Bassa'),
(666, 31, 'Bokkos'),
(667, 31, 'Jos-East'),
(668, 31, 'Jos-South'),
(669, 31, 'Jos-North'),
(670, 31, 'Kanam'),
(671, 31, 'Kanke'),
(672, 31, 'Langtang North'),
(673, 31, 'Langtang South'),
(674, 31, 'Mangu'),
(675, 31, 'Mikang'),
(676, 31, 'Pankshin'),
(677, 31, 'Quan\'pan'),
(678, 31, 'Riyom'),
(679, 31, 'Shendam'),
(680, 31, 'Wase'),
(681, 32, 'Abua/Odual'),
(682, 32, 'Ahoada East'),
(683, 32, 'Ahoada West'),
(684, 32, 'Akukutoru'),
(685, 32, 'Andoni'),
(686, 32, 'Asari-Toro'),
(687, 32, 'Bonny'),
(688, 32, 'Degema'),
(689, 32, 'Eleme'),
(690, 32, 'Emuoha'),
(691, 32, 'Etche'),
(692, 32, 'Gokana'),
(693, 32, 'Ikwerre'),
(694, 32, 'Khana'),
(695, 32, 'Obio/Akpor'),
(696, 32, 'Ogba/Egbama/Ndoni'),
(697, 32, 'Ogu/Bolo'),
(698, 32, 'Okrika'),
(699, 32, 'Omuma'),
(700, 32, 'Opobo/Nkoro'),
(701, 32, 'Oyigbo'),
(702, 32, 'Port-Harcourt'),
(703, 32, 'Tai'),
(704, 33, 'Binji'),
(705, 33, 'Bodinga'),
(706, 33, 'Dange-Shuni'),
(707, 33, 'Gada'),
(708, 33, 'Goronyo'),
(709, 33, 'Gudu'),
(710, 33, 'Gwadabawa'),
(711, 33, 'Illela'),
(712, 33, 'Isa'),
(713, 33, 'Kebbe'),
(714, 33, 'Kware'),
(715, 33, 'Raba'),
(716, 33, 'Sabon-Birni'),
(717, 33, 'Shagari'),
(718, 33, 'Silame'),
(719, 33, 'Sokoto North'),
(720, 33, 'Sokoto South'),
(721, 33, 'Tambuwal'),
(722, 33, 'Tanzaga'),
(723, 33, 'Tureta'),
(724, 33, 'Wamakko'),
(725, 33, 'Wurno'),
(726, 33, 'Yabo'),
(727, 34, 'Ardo Kola'),
(728, 34, 'Bali'),
(729, 34, 'Donga'),
(730, 34, 'Gashaka'),
(731, 34, 'Gassol'),
(732, 34, 'Ibi'),
(733, 34, 'Jalingo'),
(734, 34, 'Karim-Lamido'),
(735, 34, 'Kurmi'),
(736, 34, 'Lau'),
(737, 34, 'Sardauna'),
(738, 34, 'Takuni'),
(739, 34, 'Ussa'),
(740, 34, 'Wukari'),
(741, 34, 'Yarro'),
(742, 34, 'Zing'),
(743, 35, 'Bade'),
(744, 35, 'Bursali'),
(745, 35, 'Damaturu'),
(746, 35, 'Fuka'),
(747, 35, 'Fune'),
(748, 35, 'Geidam'),
(749, 35, 'Gogaram'),
(750, 35, 'Gujba'),
(751, 35, 'Gulani'),
(752, 35, 'Jakusko'),
(753, 35, 'Karasuwa'),
(754, 35, 'Machina'),
(755, 35, 'Nangere'),
(756, 35, 'Nguru'),
(757, 35, 'Potiskum'),
(758, 35, 'Tarmua'),
(759, 35, 'Yunisari'),
(760, 35, 'Yusufari'),
(761, 36, 'Anka'),
(762, 36, 'Bakure'),
(763, 36, 'Bukkuyum'),
(764, 36, 'Bungudo'),
(765, 36, 'Gumi'),
(766, 36, 'Gusau'),
(767, 36, 'Isa'),
(768, 36, 'Kaura-Namoda'),
(769, 36, 'Kiyawa'),
(770, 36, 'Maradun'),
(771, 36, 'Marau'),
(772, 36, 'Shinkafa'),
(773, 36, 'Talata-Mafara'),
(774, 36, 'Tsafe'),
(775, 36, 'Zurmi'),
(776, 9, 'Obudu'),
(777, 37, 'Abaji'),
(778, 37, 'Bwari'),
(779, 37, 'Gwagwalada'),
(780, 37, 'Kuje'),
(781, 37, 'Kwali'),
(782, 37, 'Municipal'),
(783, 12, 'Etsako-East'),
(785, 38, 'Foreign'),
(786, 18, 'Kaduna South'),
(787, 16, 'Aboh-Mbaise'),
(788, 9, 'Odukpani');

-- --------------------------------------------------------

--
-- Table structure for table `payments`
--

CREATE TABLE `payments` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) NOT NULL,
  `reference` varchar(100) NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `currency` char(3) NOT NULL DEFAULT 'NGN',
  `status` enum('pending','success','failed','abandoned','refunded') NOT NULL DEFAULT 'pending',
  `channel` varchar(30) DEFAULT NULL,
  `paystack_transaction_id` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `paid_at` datetime DEFAULT NULL,
  `authorization_url` varchar(500) DEFAULT NULL,
  `last_error` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `payments`
--

INSERT INTO `payments` (`id`, `booking_id`, `reference`, `amount`, `currency`, `status`, `channel`, `paystack_transaction_id`, `created_at`, `paid_at`, `authorization_url`, `last_error`) VALUES
(1, 11, 'w2g-charge-a776be4aa67b460eab337ec8d77186aa', 3000.00, 'NGN', 'failed', NULL, NULL, '2026-10-18 11:01:00', NULL, NULL, 'Paystack API request failed.'),
(2, 11, 'w2g-charge-e220681e8c0646b48edba0bb6e15ee3b', 3000.00, 'NGN', 'failed', NULL, NULL, '2026-10-18 11:01:53', NULL, NULL, 'Paystack API request failed.'),
(3, 11, 'w2g-charge-a8859774c66e49738b0133d832e5711c', 3000.00, 'NGN', 'failed', NULL, NULL, '2026-10-18 11:01:59', NULL, NULL, 'Paystack API request failed.'),
(4, 11, 'w2g-charge-e09bbe95fec44e87b68969c55c1d9178', 3000.00, 'NGN', 'failed', NULL, NULL, '2026-10-18 11:02:17', NULL, NULL, 'Paystack API request failed.'),
(5, 12, 'w2g-charge-ea5818a8476144d0a9c39d029b84a5cb', 4000.00, 'NGN', 'pending', NULL, NULL, '2026-10-18 11:34:59', NULL, 'https://checkout.paystack.com/3xh7itpk6hgz60p', NULL),
(6, 13, 'w2g-charge-d6adcb3c90d74103a4b93728e27ef4e6', 4000.00, 'NGN', 'success', 'card', '6670486072', '2026-10-18 11:35:00', '2026-10-18 11:35:22', 'https://checkout.paystack.com/t2iwkzno6qq7tmt', NULL),
(7, 14, 'w2g-charge-2a77afcaa460423a95fe31f28634523b', 3000.00, 'NGN', 'success', 'card', '6670698038', '2026-10-18 12:42:25', '2026-10-18 12:42:49', 'https://checkout.paystack.com/79tf9rir8q8cnh0', NULL),
(8, 15, 'w2g-charge-e22b41abf3014dbda84cc61ed11836e7', 4000.00, 'NGN', 'success', 'card', '6670758083', '2026-10-18 13:00:35', '2026-10-18 13:00:46', 'https://checkout.paystack.com/zgnoludtl23tlbg', NULL),
(9, 16, 'w2g-charge-8d3a0c7ff61a45e595d655416f04250f', 6500.00, 'NGN', 'success', 'card', '6671664492', '2026-10-18 18:30:47', '2026-10-18 18:32:14', 'https://checkout.paystack.com/i342rbwf1enzzxu', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `payouts`
--

CREATE TABLE `payouts` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) NOT NULL,
  `settlement_id` int(11) NOT NULL,
  `recipient_code` varchar(100) DEFAULT NULL,
  `amount` decimal(10,2) NOT NULL,
  `gross_earnings` decimal(10,2) NOT NULL,
  `recovery_offset` decimal(10,2) NOT NULL DEFAULT 0.00,
  `currency` char(3) NOT NULL DEFAULT 'NGN',
  `status` enum('queued','processing','paid','blocked','review') NOT NULL DEFAULT 'queued',
  `next_attempt_at` datetime DEFAULT NULL,
  `last_error` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `paid_at` datetime DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `payout_attempts`
--

CREATE TABLE `payout_attempts` (
  `id` int(11) NOT NULL,
  `payout_id` int(11) NOT NULL,
  `reference` varchar(100) NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `status` enum('initiating','pending','otp','success','failed','reversed','uncertain') NOT NULL DEFAULT 'initiating',
  `paystack_transfer_id` varchar(50) DEFAULT NULL,
  `transfer_code` varchar(100) DEFAULT NULL,
  `last_error` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `paystack_webhook_events`
--

CREATE TABLE `paystack_webhook_events` (
  `id` int(11) NOT NULL,
  `payload_hash` char(64) NOT NULL,
  `event_name` varchar(80) NOT NULL,
  `reference` varchar(100) DEFAULT NULL,
  `received_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `refunds`
--

CREATE TABLE `refunds` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) NOT NULL,
  `payment_id` int(11) NOT NULL,
  `reference` varchar(100) NOT NULL,
  `idempotency_key` varchar(120) DEFAULT NULL,
  `amount` decimal(10,2) NOT NULL,
  `reason` varchar(255) NOT NULL,
  `status` enum('pending','queued','success','failed','review') NOT NULL DEFAULT 'pending',
  `paystack_refund_id` varchar(50) DEFAULT NULL,
  `requested_by_user_id` int(11) DEFAULT NULL,
  `reviewed_by_user_id` int(11) DEFAULT NULL,
  `last_error` varchar(255) DEFAULT NULL,
  `next_attempt_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `processed_at` datetime DEFAULT NULL
) ;

--
-- Dumping data for table `refunds`
--

INSERT INTO `refunds` (`id`, `booking_id`, `payment_id`, `reference`, `idempotency_key`, `amount`, `reason`, `status`, `paystack_refund_id`, `requested_by_user_id`, `reviewed_by_user_id`, `last_error`, `next_attempt_at`, `created_at`, `processed_at`) VALUES
(1, 14, 7, 'w2g-refund-b8a37b595dc74d06af25391c59bb9d6c', 'customer-cancel:14', 3000.00, 'Customer cancellation before washer arrival', 'pending', '18738355', 10, NULL, NULL, NULL, '2026-10-18 12:43:09', NULL),
(2, 13, 6, 'w2g-refund-23b8141f1ffc427c9ef03bc1c62fde55', 'customer-cancel:13', 4000.00, 'Customer cancellation before washer arrival', 'pending', '18738362', 10, NULL, NULL, NULL, '2026-10-18 12:44:11', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `reviews`
--

CREATE TABLE `reviews` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) NOT NULL,
  `rating` tinyint(4) NOT NULL,
  `comment` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ;

-- --------------------------------------------------------

--
-- Table structure for table `services`
--

CREATE TABLE `services` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text DEFAULT NULL,
  `price` decimal(10,2) NOT NULL,
  `duration_minutes` int(11) NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `services`
--

INSERT INTO `services` (`id`, `name`, `description`, `price`, `duration_minutes`, `is_active`, `created_at`) VALUES
(1, 'Basic Exterior Wash', 'Hand wash, rinse and dry of the car exterior.', 3000.00, 30, 1, '2026-10-14 23:52:20'),
(2, 'Interior Cleaning', 'Vacuuming plus dashboard and seat wipe-down.', 4000.00, 45, 1, '2026-10-14 23:52:20'),
(3, 'Full Wash', 'Exterior wash and interior cleaning together.', 6500.00, 75, 1, '2026-10-14 23:52:20'),
(4, 'Premium Detailing', 'Full wash, polish, wax and tyre shine.', 15000.00, 150, 1, '2026-10-14 23:52:20');

-- --------------------------------------------------------

--
-- Table structure for table `states`
--

CREATE TABLE `states` (
  `id` int(11) NOT NULL,
  `name` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `states`
--

INSERT INTO `states` (`id`, `name`) VALUES
(1, 'Abia'),
(2, 'Adamawa'),
(3, 'Akwa Ibom'),
(4, 'Anambra'),
(5, 'Bauchi'),
(6, 'Bayelsa'),
(7, 'Benue'),
(8, 'Borno'),
(9, 'Cross River'),
(10, 'Delta'),
(11, 'Ebonyi'),
(12, 'Edo'),
(13, 'Ekiti'),
(14, 'Enugu'),
(15, 'Gombe'),
(16, 'Imo'),
(17, 'Jigawa'),
(18, 'Kaduna'),
(19, 'Kano'),
(20, 'Katsina'),
(21, 'Kebbi'),
(22, 'Kogi'),
(23, 'Kwara'),
(24, 'Lagos'),
(25, 'Nasarawa'),
(26, 'Niger'),
(27, 'Ogun'),
(28, 'Ondo'),
(29, 'Osun'),
(30, 'Oyo'),
(31, 'Plateau'),
(32, 'Rivers'),
(33, 'Sokoto'),
(34, 'Taraba'),
(35, 'Yobe'),
(36, 'Zamfara'),
(37, 'Abuja (FCT)'),
(38, 'Foreign');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('customer','washer','admin') NOT NULL DEFAULT 'customer',
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `full_name`, `email`, `phone`, `password_hash`, `role`, `is_active`, `created_at`) VALUES
(1, 'James Christopher', 'kingmilli2026@gmail.com', NULL, 'scrypt:32768:8:1$4VsVYH4hK2b5WC6q$ca99d412f957da73ceef3568770499b7e48f10ae68a5570b3c14956c7c24a17117cd810b37c7e34bd1feb5a5f3c5917f693646f3dafe2fe337d42f7070a719b6', 'admin', 1, '2026-10-15 00:16:11'),
(2, 'John Doe', 'johndoe3993@gmail.com', NULL, 'scrypt:32768:8:1$KQVAeI6MSFDDAuHH$1897fab0c580b39e09b7d8c409234ab7764b0017dfb61ccfa49eccaf65a6157d59fd8548613b355d5c6804d6c1ef9ef6241c347ee3fa1c78c3bb972bc7c8f1ba', 'customer', 1, '2026-10-15 07:13:31'),
(3, 'Femi Otedola', 'femiotedola1234@gmail.com', NULL, 'scrypt:32768:8:1$8TLtg0E1Wx9jP5CP$8b0e688ba9515dbf67093b537410b96c0913b9e0f0580668d4167c758465203229b31591b18b97314220f36b627c58d07f651b2a0eaded4f24ccb36e58c66bfe', 'washer', 1, '2026-10-15 07:25:57'),
(4, 'Gabriel Batistuta', 'gabriel@gmail.com', NULL, 'scrypt:32768:8:1$tEpVvgjSMm46agED$6639d23b3927e573d7197e14bec275cbfdd9972f8027e7b9b336652165fca0cb2b583b83a82cf49b8c3d08e4cfbb259bccb0103d9d0a27a3ce5480c1a5ef150c', 'customer', 1, '2026-10-15 09:04:46'),
(5, 'Gloria Tessy', 'gloria@gmail.com', NULL, 'scrypt:32768:8:1$FDqX0JdfRfXiG6PY$074fce9a9d6621856e7cb65c6dc7b9f12b190e9c7080b8efa66dcc250dc6c85db78372b24bf2dd976dd145e6e664b726b8d8fd9adf7bca528427b2e0c928548b', 'customer', 1, '2026-10-16 07:39:22'),
(6, 'dapo tewobola', 'dapo@gmail.com', NULL, 'scrypt:32768:8:1$n0qmrCEVgFsKbdZA$ea9c409ca9ba6dec5b9a5b0cc4e34cbaa0d5561086ba09f4d36bd77ec1ccfbffc5aa3f0e2e0e9794559c8a22482d13e9af633531574bc23d41f362f15f883d2e', 'customer', 1, '2026-10-16 08:05:51'),
(7, 'Tope Alabi', 'tope@gmail.com', '+2348106161826', 'scrypt:32768:8:1$7RFUCguNarbvhBqF$643ea16f7e0d1e9b6df7256d1a957c54cf06885d5cf4916e6d3a02e810f37a70327088ee9cb9436e00c39757f05550d2011eed87c0e682e48f4827dee1880657', 'washer', 1, '2026-10-16 22:45:51'),
(8, 'Peter Olusegun', 'peter@gmail.com', '07059810950', 'scrypt:32768:8:1$AqJw6XBU0BYCHp9g$20d8ff4197a4a24c7040c2f954c95e6af570adffb0ec7fea366e83eadaeb9bd7527f7d6881e61ac70fe3db0e8d82c4246976ce77e211a1d534085d5129130452', 'washer', 1, '2026-10-17 02:30:56'),
(9, 'Tise Stark', 'tise@gmail.com', NULL, 'scrypt:32768:8:1$ZoJ5DoI13zionCFs$60d7158b0fbac6b7e2d11784946187dbc2a673e3af0c0678dd7d209973f995ac7b7bfcedb0967f279df26e32cc3a26a6d4c0e5ac62a20b5240a6a821326e1512', 'customer', 1, '2026-10-17 02:34:04'),
(10, 'Felix', 'felix@gmail.com', NULL, 'scrypt:32768:8:1$WmsWl2J0WfVe2fZp$2dda5b50dcec4ae0917346951465910a0872f1509240f0abf04e97750b17f86c6efc44485c2df101ad1b4fee93145db801c8fd4cbbeea024db76d338b5ed728e', 'customer', 1, '2026-10-18 09:29:46'),
(11, 'peace', 'peace@gmail.com', NULL, 'scrypt:32768:8:1$fFjD6WsziyakEAoW$4ebe61e3f5d99717e1b37b326047928ec46a16f7d4ccbf5eaa99c4e106a737aed22e9dcf18516c108a4460faaf2f46b78fac709ee655b3804b30ec36a690e70a', 'customer', 1, '2026-10-20 11:42:19');

-- --------------------------------------------------------

--
-- Table structure for table `vehicles`
--

CREATE TABLE `vehicles` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `make` varchar(50) NOT NULL,
  `model` varchar(50) NOT NULL,
  `year` smallint(6) DEFAULT NULL,
  `plate_number` varchar(20) NOT NULL,
  `image_path` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `vehicles`
--

INSERT INTO `vehicles` (`id`, `user_id`, `make`, `model`, `year`, `plate_number`, `image_path`, `created_at`) VALUES
(1, 2, 'Toyota', 'Corolla', 2010, 'ABC-123XY', NULL, '2026-10-15 07:15:13'),
(2, 6, 'Prado', 'Prado', 2016, 'AGG-2344', 'cd2948d461e844fe8747247f8e04730b.jpg', '2026-10-16 22:40:32'),
(3, 9, 'G-wagon', 'Mercedez', 2022, 'STARK-011', NULL, '2026-10-17 02:34:54'),
(4, 10, 'Toyota', 'Corolla', 2027, 'ABC-123XY', NULL, '2026-10-18 09:30:24');

-- --------------------------------------------------------

--
-- Table structure for table `washer_profiles`
--

CREATE TABLE `washer_profiles` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `lga_id` int(11) DEFAULT NULL,
  `approval_status` enum('pending','approved','suspended') NOT NULL DEFAULT 'pending',
  `is_available` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `paystack_recipient_code` varchar(100) DEFAULT NULL,
  `payout_bank_name` varchar(100) DEFAULT NULL,
  `payout_account_name` varchar(100) DEFAULT NULL,
  `payout_account_last4` char(4) DEFAULT NULL,
  `payout_recovery_balance` decimal(10,2) NOT NULL DEFAULT 0.00
) ;

--
-- Dumping data for table `washer_profiles`
--

INSERT INTO `washer_profiles` (`id`, `user_id`, `lga_id`, `approval_status`, `is_available`, `created_at`, `paystack_recipient_code`, `payout_bank_name`, `payout_account_name`, `payout_account_last4`, `payout_recovery_balance`) VALUES
(1, 3, NULL, 'approved', 1, '2026-10-15 07:25:57', NULL, NULL, NULL, NULL, 0.00),
(2, 7, 513, 'approved', 1, '2026-10-16 22:45:51', NULL, NULL, NULL, NULL, 0.00),
(3, 8, 514, 'approved', 1, '2026-10-17 02:30:56', NULL, NULL, NULL, NULL, 0.00);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `bookings`
--
ALTER TABLE `bookings`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_bookings_customer` (`customer_id`),
  ADD KEY `idx_bookings_washer_time` (`washer_id`,`scheduled_at`),
  ADD KEY `fk_bookings_vehicle` (`vehicle_id`),
  ADD KEY `fk_bookings_service` (`service_id`),
  ADD KEY `fk_bookings_lga` (`lga_id`);

--
-- Indexes for table `booking_settlements`
--
ALTER TABLE `booking_settlements`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_settlements_booking` (`booking_id`),
  ADD UNIQUE KEY `uq_settlements_payment` (`payment_id`);

--
-- Indexes for table `commission_entries`
--
ALTER TABLE `commission_entries`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_commission_event_key` (`event_key`),
  ADD KEY `fk_commission_entries_settlement` (`settlement_id`);

--
-- Indexes for table `lgas`
--
ALTER TABLE `lgas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `state_id` (`state_id`);

--
-- Indexes for table `payments`
--
ALTER TABLE `payments`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_payments_reference` (`reference`),
  ADD UNIQUE KEY `uq_payments_paystack_transaction` (`paystack_transaction_id`),
  ADD KEY `fk_payments_booking` (`booking_id`);

--
-- Indexes for table `payouts`
--
ALTER TABLE `payouts`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_payouts_booking` (`booking_id`),
  ADD KEY `idx_payouts_retry` (`status`,`next_attempt_at`),
  ADD KEY `fk_payouts_settlement` (`settlement_id`);

--
-- Indexes for table `payout_attempts`
--
ALTER TABLE `payout_attempts`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_payout_attempts_reference` (`reference`),
  ADD UNIQUE KEY `uq_payout_attempts_transfer_id` (`paystack_transfer_id`),
  ADD KEY `idx_payout_attempts_payout` (`payout_id`,`status`);

--
-- Indexes for table `paystack_webhook_events`
--
ALTER TABLE `paystack_webhook_events`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_webhook_payload_hash` (`payload_hash`);

--
-- Indexes for table `refunds`
--
ALTER TABLE `refunds`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_refunds_reference` (`reference`),
  ADD UNIQUE KEY `uq_refunds_idempotency_key` (`idempotency_key`),
  ADD UNIQUE KEY `uq_refunds_paystack_refund_id` (`paystack_refund_id`),
  ADD KEY `idx_refunds_booking` (`booking_id`,`status`),
  ADD KEY `idx_refunds_retry` (`status`,`next_attempt_at`),
  ADD KEY `fk_refunds_payment` (`payment_id`),
  ADD KEY `fk_refunds_requester` (`requested_by_user_id`),
  ADD KEY `fk_refunds_reviewer` (`reviewed_by_user_id`);

--
-- Indexes for table `reviews`
--
ALTER TABLE `reviews`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_reviews_booking` (`booking_id`);

--
-- Indexes for table `services`
--
ALTER TABLE `services`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `states`
--
ALTER TABLE `states`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_users_email` (`email`);

--
-- Indexes for table `vehicles`
--
ALTER TABLE `vehicles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_vehicles_user_plate` (`user_id`,`plate_number`);

--
-- Indexes for table `washer_profiles`
--
ALTER TABLE `washer_profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_washer_profiles_user` (`user_id`),
  ADD KEY `fk_washer_profiles_lga` (`lga_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `bookings`
--
ALTER TABLE `bookings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `booking_settlements`
--
ALTER TABLE `booking_settlements`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `commission_entries`
--
ALTER TABLE `commission_entries`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `lgas`
--
ALTER TABLE `lgas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=789;

--
-- AUTO_INCREMENT for table `payments`
--
ALTER TABLE `payments`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT for table `payouts`
--
ALTER TABLE `payouts`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `payout_attempts`
--
ALTER TABLE `payout_attempts`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `paystack_webhook_events`
--
ALTER TABLE `paystack_webhook_events`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `refunds`
--
ALTER TABLE `refunds`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `reviews`
--
ALTER TABLE `reviews`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `services`
--
ALTER TABLE `services`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `states`
--
ALTER TABLE `states`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=39;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT for table `vehicles`
--
ALTER TABLE `vehicles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `washer_profiles`
--
ALTER TABLE `washer_profiles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `bookings`
--
ALTER TABLE `bookings`
  ADD CONSTRAINT `fk_bookings_customer` FOREIGN KEY (`customer_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_bookings_lga` FOREIGN KEY (`lga_id`) REFERENCES `lgas` (`id`),
  ADD CONSTRAINT `fk_bookings_service` FOREIGN KEY (`service_id`) REFERENCES `services` (`id`),
  ADD CONSTRAINT `fk_bookings_vehicle` FOREIGN KEY (`vehicle_id`) REFERENCES `vehicles` (`id`),
  ADD CONSTRAINT `fk_bookings_washer` FOREIGN KEY (`washer_id`) REFERENCES `washer_profiles` (`id`);

--
-- Constraints for table `booking_settlements`
--
ALTER TABLE `booking_settlements`
  ADD CONSTRAINT `fk_settlements_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  ADD CONSTRAINT `fk_settlements_payment` FOREIGN KEY (`payment_id`) REFERENCES `payments` (`id`);

--
-- Constraints for table `commission_entries`
--
ALTER TABLE `commission_entries`
  ADD CONSTRAINT `fk_commission_entries_settlement` FOREIGN KEY (`settlement_id`) REFERENCES `booking_settlements` (`id`);

--
-- Constraints for table `lgas`
--
ALTER TABLE `lgas`
  ADD CONSTRAINT `fk_lgas_state` FOREIGN KEY (`state_id`) REFERENCES `states` (`id`);

--
-- Constraints for table `payments`
--
ALTER TABLE `payments`
  ADD CONSTRAINT `fk_payments_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`);

--
-- Constraints for table `payouts`
--
ALTER TABLE `payouts`
  ADD CONSTRAINT `fk_payouts_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  ADD CONSTRAINT `fk_payouts_settlement` FOREIGN KEY (`settlement_id`) REFERENCES `booking_settlements` (`id`);

--
-- Constraints for table `payout_attempts`
--
ALTER TABLE `payout_attempts`
  ADD CONSTRAINT `fk_payout_attempts_payout` FOREIGN KEY (`payout_id`) REFERENCES `payouts` (`id`);

--
-- Constraints for table `refunds`
--
ALTER TABLE `refunds`
  ADD CONSTRAINT `fk_refunds_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  ADD CONSTRAINT `fk_refunds_payment` FOREIGN KEY (`payment_id`) REFERENCES `payments` (`id`),
  ADD CONSTRAINT `fk_refunds_requester` FOREIGN KEY (`requested_by_user_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_refunds_reviewer` FOREIGN KEY (`reviewed_by_user_id`) REFERENCES `users` (`id`);

--
-- Constraints for table `reviews`
--
ALTER TABLE `reviews`
  ADD CONSTRAINT `fk_reviews_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`);

--
-- Constraints for table `vehicles`
--
ALTER TABLE `vehicles`
  ADD CONSTRAINT `fk_vehicles_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `washer_profiles`
--
ALTER TABLE `washer_profiles`
  ADD CONSTRAINT `fk_washer_profiles_lga` FOREIGN KEY (`lga_id`) REFERENCES `lgas` (`id`),
  ADD CONSTRAINT `fk_washer_profiles_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
