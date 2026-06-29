<?php
/*
#############################################################################################################################
#                                                                                                                           #
#                                                                                                                           #
#  Principy programovacich jayzku a OOP - IPP                                                                               #    
#  Projekt c. 2                                                                                                             #
#                                                                                                                           #
#  Autor: Oliver Golec, xgolec00@stud.fit.vutbr.cz                                                                          #
#  Datum: 12. 4. 2021                                                                                                       #
#  Nazov suboru: test.php                                                                                                   #
#                                                                                                                           #
#  Popis: Automaticke testovanie interpret.py a test.php                                                                    #
#                                                                                                                           #
#############################################################################################################################
*/

// Udaje o parametroch prikazoveho riadku
$ops = array("directory" => '.', "parse-script" => 'parse.php', "int-script" => 'interpret.py', "jexamxml" => '/pub/courses/ipp/jexamxml/jexamxml.jar', "jexamcfg" => '/pub/courses/ipp/jexamxml/options',
                 "parse-only" => false, "int-only" => false, "recursive" => false);

check_args($argc, $argv, $ops);
$total_tests = $succesful = $failed = 0;

$file_list = array();
get_files($ops["directory"], $file_list, $ops["recursive"], $ops);
$tests = array();
run_tests($file_list, $ops, $successful, $failed, $tests);


// Vykonavanie jednotlivych testov
function run_tests($file_list, $ops, &$successful, &$failed, &$tests){

    $cntr = 0;
    foreach($file_list as $file){

        $test = array("test_num" => ++$cntr, "filename" => $file,"rc" => null, "out" => ' ', "refout" => ' ', "refrc" => ' ', 'success' => true);

        $success = true;

        // Nazov suboru bez suffixu
        $filename = preg_replace('/\.src/', '', $file);
        
        // Ak je potrebne, vytvoria sa testovacie subory
        $suffixes = array(".rc", ".out", ".in");
        $cnt = 0;
        foreach($suffixes as $val){
            if(!is_file($filename . $val)){
                if($cnt == 0){
                    $fp_new_rc = fopen($filename . $val, "w+");
                    fwrite($fp_new_rc, "0");
                    fclose($fp_new_rc);
                }   

                else{
                    if(!touch($filename . $val)){
                    exit(1);
                    }
                }
            }

            if($cnt == 1){
                $test["refout"] = file_get_contents($filename . $val);
            }

            if($cnt == 0){
                $test["refrc"] = file_get_contents($filename . $val);
            }

            $cnt++;
        }

        $phpscript = $ops["parse-script"];
        $pythonscript = $ops["int-script"];
        $command_php = "php7.4 " .  $phpscript ." <" . $file . " >tmp.out";
        $command_python = "python3.8 " . $pythonscript ." --input=" .$filename . ".in" .  " --source=" . "tmp.out" . " >tmp2.out";
        if($ops["int-only"]){
            $command_python = "python3.8 " . $pythonscript . " --input=" .$filename . ".in" .  " --source=" . $file . " >tmp2.out";
        }

        $output=null;
        $retval=null;

        $out_file = "tmp.out";
        $rc_file = "tmp.rc";
        $out2_file = "tmp2.out";
        $rc2_file = "tmp2.rc";

        if(!$ops["int-only"]){
            exec($command_php, $output, $retval);

            if($ops["parse-only"]){
                $test["rc"] = $retval;
                $test["out"] = file_get_contents("tmp.out");
            }

            if($retval != 0 && !$ops["parse-only"]){
                $success = false;
            }

            $fp_rc = fopen($rc_file, "w+");
            fwrite($fp_rc, $retval);
            $rcret = $retval;

            exec('diff -q -Z ' . $filename . ".rc" . " " . $rc_file, $output, $retval);

            if($retval != 0 && $ops["parse-only"]){
                $success = false;
            }
        
            if($rcret == 0){
                if($ops["parse-only"]){
                    if(filesize($out_file) && filesize($filename . ".out")){
                        exec('java -jar ' . $ops["jexamxml"] . " " . $filename . ".out" . " " . $out_file . " " . $ops["jexamcfg"], $output, $retval);
                    }

                    if($retval != 0){
                        $success = false;
                    }
                }
            }
        }

        if(!$ops["parse-only"] && $success){
            
            exec($command_python, $output, $retval);

            $test["rc"] = $retval;
            $test["out"] = file_get_contents("tmp2.out");
            $rcret = $retval;

            $fp_rc2 = fopen($rc2_file, "w+");
            fwrite($fp_rc2, $retval);
            
            exec('diff -q -Z ' . $filename . ".rc" . " " . $rc2_file, $output, $retval);
            if($retval != 0){
                $success = false;
            }
            
            if($rcret == 0){
                exec('diff -q -Z ' . $filename . ".out" . " " . $out2_file, $output, $retval);
                if($retval != 0){
                    $success = false;
                }
            }
        }

        if($success == true){
            $successful++;
        }

        else{
            $failed++;
        }
        $test['success'] = $success;
        array_push($tests, $test);            
    
        // Odstranenie vsetkych docasnych suborov
        if(is_file($out_file)){
        unlink($out_file);
        }

        if(is_file($rc_file)){
            unlink($rc_file);
        }

        if(is_file($out2_file)){
            unlink($out2_file);
        }

        if(is_file($rc2_file)){
            unlink($rc2_file);
        }
    }
}

generate_html($successful, $failed, $tests);


// Prechadzanie specifikovaneho adresara, pripadne vsetkych podadresarov
function get_files($directory, &$file_list, $recursive){

    foreach (scandir($directory) as $file){

        if ($file == '.' || $file == '..') {
            continue;
        }

        else if(!is_dir($directory . "/" . $file)){
            if(preg_match("/.*src$/", $file)){
                $file_list[] = $directory . "/" . $file;
            }
        }

        else{
            if($recursive == true){
                get_files($directory . "/" . $file, $file_list, $recursive);
            }
        }
    }
}

// Kontrola argumentov
function check_args($argc, $argv, &$ops){

    if($argc == 2){

        if($argv[1] == "--help"){

            print_help();
            exit(0);
        }
    }

    // Kazdy parameter sa vyskytuje najviac raz
    foreach(array_count_values($argv) as $vals){

        if($vals > 1){ exit(10); }
    }

    // Prvy parameter, nazov skriptu test.php je nepotrebny
    array_shift($argv);


    foreach($argv as $value){

        if(preg_match("/^--directory=.*$/", $value)){
            $ops["directory"] = explode('=', $value, 2)[1];
            if(!file_exists($ops["directory"])){
                exit(41);
            }
        }

        else if(preg_match("/^--parse-script=.*$/", $value)){
            $ops["parse-script"] = explode('=', $value, 2)[1];
        }

        else if(preg_match("/^--int-script=.*$/", $value)){
            $ops["int-script"] = explode('=', $value, 2)[1];
        }

        else if(preg_match("/^--jexamxml=.*$/", $value)){
            $ops["jexamxml"] = explode('=', $value, 2)[1];
        }

        else if(preg_match("/^--jexamcfg=.*$/", $value)){
            $ops["jexamcfg"] = explode('=', $value, 2)[1];
        }

        else if(preg_match("/^--recursive$/", $value)){
            $ops["recursive"] = true;
        }

        else if(preg_match("/^--parse-only$/", $value)){
            $ops["parse-only"] = true;
        }

        else if(preg_match("/^--int-only$/", $value)){
            $ops["int-only"] = true;
        }

        else{
            exit(10);
        }
    }

    if(!$ops['parse-only']){
        if(!file_exists($ops["int-script"])){
            exit(41);
        }
    }

    if(!$ops['int-only']){
        if(!file_exists($ops["parse-script"])){
            exit(41);
        }
    }

    if($ops['parse-only']){
        if(!file_exists($ops["jexamxml"])){
            exit(41);
        }

        if(!file_exists($ops["jexamcfg"])){
            exit(41);
        }
    }
}

// Vypise help
function print_help(){
    echo "Tento skript sluzi pre automaticke testovanie
    skriptov interpret.py a parse.php\n";
}

// Generovanie vystupneho html suboru
function generate_html($succesful, $failed, $tests){
    $total = $succesful + $failed;
    $rate = 100;
    if($failed != 0){
        $rate = $succesful / $total * 100;
        $rate = round($rate,2);
    }


    print("<!DOCTYPE html>
    <html>
    <body>
    <style>
    .header1{
        background-color: #4C4C4C;
        text-align: center;
		font-size: 32px;
      	color: white;
        margin: 0 auto;
      	display: block;
    }
    .header2{
      background-color: #9F9F9F;
      color: black;
      text-align: center;
      width: 300px;
      display: table;
      margin: 0 auto;
      font-size: 20px;
    }
      .testheader{
      	background-color: #4C4C4C;
      	font-size: 25px;
      	color: white;
      }
      
      .resultfail{
     	 background-color: #FF5300;
        color: black;
      	font-size: 15px;
      }

      .resultsuccess{
        background-color: #ADFF2F;
        color: black;
        font-size: 15px;
    }

    </style>
      <div class=\"header1\">
        <h1>IPP 2021 test results</h1>
        	<div class=\"header2\">
    		<p>Total tests: $total<br>
    		Successful: $succesful<br>
    		Failed: $failed<br>
             Success rate: $rate%</p>
        </div>
      </div>
    ");

    foreach($tests as $test){

        $test_num = $test["test_num"];
        $rc = $test["rc"];
        $out = $test["out"];
        $rcref = $test["refrc"];
        $outref = $test["refout"];
        $filename = $test["filename"];
        $status = 'Fail';
        if($test['success'] == true){
            $status = 'Success';
        }


        if($test['success'] == false){
            print("
            <div class=\"testheader\">
            <p>$test_num. $filename</p>
                <div class= \"resultfail\">
                <p>Status: $status</p>
                <p> Return value: $rc</p>
                <p>Expected return value: $rcref</p>
                <p> Output: $out</p>
                <p> Expected output: $outref</p>
                </div>
            </div>
                
                </body>
                </html>
            ");
        }

        else{
            print("
            <div class=\"testheader\">
            <p>$test_num. $filename</p>
                <div class= \"resultsuccess\">
                <p>Status: $status</p>
                <p> Return value: $rc</p>
                <p>Expected return value: $rcref</p>
                <p> Output: $out</p>
                <p> Expected output: $outref</p>
                </div>
            </div>
                
                </body>
                </html>
            ");
        }

    }
}

?>