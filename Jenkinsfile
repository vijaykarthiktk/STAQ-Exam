// STQA Jenkins pipeline
// Agent prerequisites: Python 3, Node.js/npm, Apache JMeter, Google Chrome.
// Run order is the exam order: Selenium (6) -> Cypress (1) -> JMeter (3) -> Reports.
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo 'Checked out STQA project'
            }
        }

        stage('Selenium POM Tests (6 scenarios)') {
            steps {
                dir('selenium-pom') {
                    sh '''
                        python3 -m venv venv
                        venv/bin/pip install -r requirements.txt
                        HEADLESS=1 venv/bin/python run_all_tests.py
                    '''
                }
            }
        }

        stage('Cypress Test (1 scenario)') {
            steps {
                dir('cypress') {
                    sh '''
                        npm install
                        npx cypress run
                    '''
                }
            }
        }

        stage('JMeter Load Tests (3 scenarios)') {
            steps {
                sh '''
                    jmeter -n -t jmeter/OrangeHRM_LoadTest.jmx \
                           -l reports/jmeter-results.jtl \
                           -e -o reports/jmeter-dashboard
                '''
            }
        }

        stage('Publish Reports') {
            steps {
                echo 'Publishing Extent report, JMeter dashboard, screenshots and logs'
                publishHTML(target: [
                    allowMissing: false,
                    alwaysLinkToLastBuild: true,
                    keepAll: true,
                    reportDir: 'reports',
                    reportFiles: 'extent-report.html',
                    reportName: 'Extent Report (Selenium)'
                ])
                publishHTML(target: [
                    allowMissing: true,
                    alwaysLinkToLastBuild: true,
                    keepAll: true,
                    reportDir: 'reports/jmeter-dashboard',
                    reportFiles: 'index.html',
                    reportName: 'JMeter Dashboard'
                ])
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            echo 'Pipeline finished. Reports archived under reports/.'
        }
        success {
            echo 'All stages completed successfully.'
        }
        failure {
            echo 'A stage failed - check the archived reports/logs for details.'
        }
    }
}
