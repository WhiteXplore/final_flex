import { Module } from '@nestjs/common';
import { UnscheduledMeetingsSpecialService } from './unscheduled_meetings_special.service';
import { UnscheduledMeetingsSpecialController } from './unscheduled_meetings_special.controller';
import { TypeOrmModule } from '@nestjs/typeorm';
import { UnscheduledMeetingsSpecial } from './entities/unscheduled_meetings_special.entity';
@Module({
  imports: [TypeOrmModule.forFeature([UnscheduledMeetingsSpecial])],
  controllers: [UnscheduledMeetingsSpecialController],
  providers: [UnscheduledMeetingsSpecialService],
})
export class UnscheduledMeetingsSpecialModule {}
